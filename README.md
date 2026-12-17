# Hero vs Monster

    pip install -r requirements.txt
    python main.py

## ملفات الصور والفيديو

- خلفية الزهرة: `resources/images/backgrounds/background_venus.jpg`
- المستوى الثالث: وحش صخري واحد على خلفية عطارد
  `resources/images/backgrounds/mercury.jpeg`
- فيديو مقدمة المستوى الثالث (اختياري): `resources/videos/mercury.mp4`
- صور البطل الأول: `resources/images/hero/stop.png`, `fire.png`, `left.png`,
  `right.png`, `up.png`
- صور البطل الثاني: `resources/images/hero/doro1.png` إلى `doro5.png`
- Doro يضرب بالسيف بزر Space: doro2 للهجوم، doro4 لليسار، doro5 لليمين،
  وdoro3 للأعلى.
- فيديو الانتقال بعد الفوز بالمستوى الأول: `resources/videos/vedio.mp4`
- صوت ترحيب الزهرة والصفير: `resources/sounds/venus_intro.wav`
- تظهر أرواح البطل كأيقونات فقط، من دون شريط صحة.

يستخدم تشغيل الفيديو برنامج FFmpeg. إذا لم يكن FFmpeg أو ملف الفيديو متوفراً،
تتجاوز اللعبة الفيديو وتتابع اللعب.

## إضافة مستوى جديد

أنشئ ملف JSON مرقماً داخل `game/model/levels/`، مثلاً `5.json`. يقرأه
اللعب تلقائياً؛ لا تعدّل `Settings` أو حلقة اللعبة. استخدم عالماً موجوداً
وقيمة `behaves_like` لسلوك وحش مسجل، مثلاً:

```json
{
  "world": "venus",
  "behaves_like": 2,
  "monster_image": "images/monsters/new_boss.png",
  "monster_health": 8
}
```

القيم المشتركة موجودة في `defaults.json`. الملفات الجديدة مفعّلة افتراضياً؛
اكتب `"enabled": false` لإبقاء ملف مستوى غير مفعّل.

## سيناريو التدريب

يُقرأ العرض التعليمي تلقائياً من `resources/tutorial/tutorial.json` عند تشغيل
اللعبة. عدّل خطوات `steps` لتغيير الحركة أو إطلاق النار والنص والمدة. أثناء
العرض، Enter أو زر Next ينقل للخطوة التالية، وEscape أو Skip ينهيه ويعرض اختيار
البطل.

## Performance measurements

The game writes timing summaries to `game_performance.log` in the working
directory. Level loads and shots are logged individually; per-frame updates
are summarized every 60 calls with average and maximum duration in milliseconds.
To measure another method, add `@measure_performance("operation.name")` above
it, or set `report_every` to aggregate multiple calls.

## Game event actions

The `@log_events` aspect publishes each recorded event through
`EVENT_MONITOR`. Subscribe a callback to an event to add behavior without
changing the operation that produced it. The game currently listens for
`monster.defeated` to increment `GameStats.monsters_defeated` and show a
temporary HUD notification.

## سيناريو التدريب

يُقرأ العرض التعليمي تلقائياً من `resources/tutorial/tutorial.json` عند تشغيل
اللعبة. عدّل خطوات `steps` لتغيير الحركة أو إطلاق النار والنص والمدة. أثناء
العرض، Enter أو زر Next ينقل للخطوة التالية، وEscape أو Skip ينهيه ويعرض اختيار
البطل.
