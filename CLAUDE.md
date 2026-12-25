# VertexResale: pixel-art videos for TikTok @ninata.pubgm

Owner writes in Russian; all reports to him are in Russian, short and simple.

## Hard content rules (from the owner)
- NO prices, amounts, payment details, or admin username. Telegram is always `@VertexResale` (gateway channel with a link to the shop).
- The only promises allowed: видео аккаунта до оплаты; перепривязка почты на покупателя; гарант или возврат; помощь после покупки. Never "100% безопасно", "без бана", numbers of clients, reviews or subscribers.
- Heroes: Ахмед (left, cap, voice A) and Асхаб (right, black jacket, voice S). They call each other by name. Adult male voices only.
- Humour first, the channel shown on screen in every video. No PUBG logo, characters or music, no politics, religion, insults, gambling, real people or other brands. Family-friendly.
- Each video 24-35 seconds, a new story each time (see posts.json; do not repeat plots). A hook in the first line.

## Making an episode
1. `engine/setup.sh` once per fresh workspace.
2. Append an episode to `engine/new_eps.py` (copy the pattern of `mama2`), 9-12 lines. Line = (voice, spoken text, on-screen chunks split by |, pause after, shot, options).
   - Spoken text: put U+0301 after a stressed vowel when espeak would get it wrong; the brand is spoken with `{V}`, shown as `{N}`. Chunks must have the same words, 1-3 per chunk, max ~16 characters.
   - Shots: `A`/`S` close-up of the speaker: arm (A: phone, shock, point, down; S: head, up, point, down), emo ('', smile, sad, shock), look (A about .8, S about -.8), card=(big text, small text, 0 blue / 1 red), conf=1 confetti.
     `W` wide with a= and s= arms, end=1 on the LAST line (shows the channel plate). `P` phone: ui='gate' (search, channel), 'pick' (feed, video), 'chat' with name, sub, col, msgs=[(1 mine / 0 theirs, [lines up to 15 chars])], 3-4 messages.
     `B` billboard with Ахмед (voice A), three consecutive lines n=1,2,3 with board=('TITLE',(('LABEL','icon'),...x3)), icons clock vid mail shield help. `C` promise card, all=1 when all promises are being listed.
     shop=1 on every line puts the scene in the pixel shop.
   - Every episode has at least one `gate` shot and ends with a W end=1 line.
   - NEW_MOOD: fun, tense or shop.
3. `cd engine && python3 -W ignore voice.py EP 2>/dev/null`: a LOW line is unclear, reword it (the brand line may stay LOW).
4. `python3 render.py EP still`, look at `st_EP.png`: no text cut off or overlapping.
5. `./make.sh EP VertexResale_rolik_N_slug`, look at `check_EP.png`; ffprobe must show h264 1080x1920 plus aac.
6. Commit the mp4 and code, push to main. Link: `https://raw.githubusercontent.com/fharutyunyan5-droid/vertexresale-video/main/videos/FILE.mp4`. Add the entry to posts.json.

## Publishing (Metricool, brand 9263710, Asia/Yerevan, 18:00)
createScheduledPost: autoPublish true, provider tiktok, text = caption + 3-4 hashtags, tiktokData: title (required), privacyOption PUBLIC_TO_EVERYONE, commercialContentOwnBrand true, isAigc true. Free plan: 20 posts a month in total; stop at 20. One post a day at most; never two on the same day.
