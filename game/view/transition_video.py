import os
import shutil
import subprocess

import pygame


class TransitionVideo:
    """Render an optional FFmpeg video into the game window."""

    FPS = 30

    def __init__(self, screen, path, audio_path=None):
        self.screen = screen
        self.path = path
        self.audio_path = audio_path

    def play(self):
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg or not os.path.isfile(self.path):
            print("Transition video skipped: install FFmpeg and add the video at %s"
                  % self.path)
            return False

        width, height = self.screen.get_size()
        frame_size = width * height * 3
        command = [
            ffmpeg,
            "-loglevel", "error",
            "-re",
            "-i", self.path,
            "-an",
            "-vf",
            "scale=%d:%d:force_original_aspect_ratio=increase,"
            "crop=%d:%d,fps=%d"
            % (width, height, width, height, self.FPS),
            "-f", "rawvideo",
            "-pix_fmt", "rgb24",
            "pipe:1",
        ]

        process = None
        audio_channel = None
        audio_sound = None
        try:
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                bufsize=frame_size * 2,
            )
            if self.audio_path:
                if not os.path.isfile(self.audio_path):
                    print("Transition audio file not found: %s" % self.audio_path)
                else:
                    try:
                        audio_sound = pygame.mixer.Sound(self.audio_path)
                        audio_channel = audio_sound.play()
                        if audio_channel is not None:
                            audio_channel.set_volume(1.0)
                    except (pygame.error, FileNotFoundError) as error:
                        print("Transition audio could not be played (%s)" % error)

            clock = pygame.time.Clock()
            frames_played = 0
            while True:
                frame = self._read_frame(process.stdout, frame_size)
                if len(frame) != frame_size:
                    break

                image = pygame.image.frombuffer(frame, (width, height), "RGB")
                self.screen.blit(image, (0, 0))
                pygame.display.flip()
                frames_played += 1
                clock.tick(self.FPS)

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.event.post(event)
                        return False
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        process.terminate()
                        return False

            return_code = process.wait()
            if return_code and frames_played == 0:
                print("Transition video could not be decoded: %s" % self.path)
            return frames_played > 0
        except OSError as error:
            print("Transition video could not be played (%s)" % error)
            return False
        finally:
            if audio_channel is not None:
                audio_channel.stop()
            if process is not None:
                if process.poll() is None:
                    process.terminate()
                    process.wait()
                if process.stdout is not None:
                    process.stdout.close()

    @staticmethod
    def _read_frame(stream, frame_size):
        data = bytearray()
        while len(data) < frame_size:
            chunk = stream.read(frame_size - len(data))
            if not chunk:
                break
            data.extend(chunk)
        return bytes(data)
