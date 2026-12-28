# Web Test — Panda API Tasks Page

## Yeh folder kya hai

Is folder me ek hi khaas cheez hai: **panda-api-tasks page** — ek aisi web page
jo Panda server ki saari **17 APIs** ko ek-ek karke chala kar sikhati hai.
Page ke **do versions** hain — content dono ka ek hi hai, sirf bhasha alag hai:

- **panda-api-tasks.html** — Hindi version (simple Hindi + English mix)
- **panda-api-tasks-english.html** — English version

Jo version pasand aaye, wahi kholo — dono bilkul ek jaise chalte hain.
Har API ke liye ek **task card** hai: button dabao, API chalegi, jawab neeche
dikh jayega, aur saath me yeh bhi likha hai ki kaam hua ya nahi, yeh **verify**
kaise karna hai.

Server chalana nahi aata? Pehle `services/panda/SETUP.md` padho — wahan
clone karne se lekar server start karne tak sab kuch step-by-step hai.

## Page kaise kholein

**Sabse best tareeka — page ko server se hi kholo.** Panda server khud
yeh page serve karta hai:

1. Panda server chalao — woh `http://localhost:5000` par sunega, ya jis
   bhi machine par chal raha hai uske address par.
2. Browser me yeh address kholo:
   - Hindi version: `http://localhost:5000/web-test`
   - English version: `http://localhost:5000/web-test/english`
   (Server kisi dusri machine par hai toh `localhost` ki jagah us
   machine ka address likho.)
3. Base URL apne aap server ke address se bhar jayega — kuch karne ki
   zaroorat nahi.

Page server se khulegi toh page aur APIs ka address ek hi hoga
(same-origin), isiliye **CORS wali dikkat aayegi hi nahi** — har button
chalega, har jawab page par dikhega, aur cookies bhi bilkul sahi
chalengi.

**Purana tareeka (sirf file kholna) — chal sakta hai, par dikkat ke
saath.** Is folder ki HTML file ko double-click karke khologe toh
browser ke address bar me file ka path dikhega (`file://...`), server ka
address nahi. Aisi page jab server ko call karti hai toh browser use
dusra address samajhta hai aur jawab padhne se rok deta hai — yahi woh
**CORS error** hai. Isiliye jab bhi page use karni ho, upar wala
server wala tareeka hi apnao.
3. Page ke sabse upar **Base URL** wala box hai. Wahan apne server ka
   address likho:
   - Apne computer par server hai toh: `http://localhost:5000`
   - Kisi dusri machine par server hai toh: `http://<us-machine-ka-address>:5000`
4. Base URL badalte hi page ke saare URLs aur saare JSON apne aap naye
   address se ban jayenge. Ab neeche ke tasks ek-ek karke karo.

## Ek task card kaise padhein

Har card me yeh cheezein hamesha isi order me milti hain:

1. **Task number aur naam** — jaise "Task 7: Session Create".
2. **Best tareeka** — us API ke liye sabse sahi raasta: Browser, Postman,
   ya yahi page. (Cookie wale tasks ke liye Browser best hai, kyunki cookie
   browser me hi store hoti hai. Header/body wale tasks ke liye yeh page ya
   Postman best hai, kyunki browser ke address bar se header nahi bhej sakte.)
3. **API line** — API kaisa dikhta hai: `METHOD + poora URL`,
   jaise `GET http://localhost:5000/sessions/create?data=mera-data`.
4. **Parameters** — URL ke saath kya jaata hai (`?data=...`), header me kya
   jaata hai (`Authorization: Bearer ...`), ya body me kya jaata hai — sab
   simple shabdon me.
5. **Fetch JSON** — button ke bilkul bagal me woh JSON dikhta hai jo
   JavaScript ki `fetch()` call server ko bhejegi. **Jo JSON dikhta hai,
   wahi jata hai** — koi input (data, token, username/password) badlo toh
   JSON turant live update ho jata hai. Button dabane ka matlab hai: yahi
   JSON server ko bhej do.
6. **Button** — dabate hi request jati hai; neeche **status** (200, 401,
   410...) aur server ka **JSON jawab** dikhta hai. GET wale tasks me
   "Browser me seedha kholo" link bhi hai — woh URL naye tab me khol deta
   hai.
7. **Verification** — kaam sach me hua ya nahi, yeh pakadne ke saare
   tareeke: browser side se aur server side se (neeche samjhaya hai).

## Fetch JSON ko samjho

```json
{
  "url": "http://localhost:5000/auth/login",
  "method": "POST",
  "headers": { "Content-Type": "application/json" },
  "credentials": "include",
  "body": { "username": "arjun", "password": "arjun123" }
}
```

- **url** — request kahan jayegi (Base URL + API ka raasta).
- **method** — GET (sirf lena), POST (bhejkar kuch karwana), PUT/PATCH
  (badalna), DELETE (mitaana).
- **headers** — request ke saath chhupi hui extra jaankari, jaise token.
- **credentials: "include"** — iska matlab: browser apni cookies is request
  ke saath bheje, aur server jo cookie wapas de use rakh le. Cookie wale
  tasks isi ki wajah se kaam karte hain.
- **body** — POST/PUT/PATCH me bheja jaane wala asal data (JSON me).

## Token apne aap aage lag jata hai

Do jagah page tumhari madad khud karta hai:

- **Task 10** (Token Session Create) se jo **UUID token** milega, woh
  Task 11, 12 aur 16 ke JSON me apne aap bhar jayega.
- **Task 13** (Login) se jo **JWT** milega, woh Task 14 aur 17 ke
  `Authorization` header me apne aap bhar jayega.

Chaaho toh kisi bhi task ke token wale box me khud ka token paste karke
bhi try kar sakte ho — galat token daalkar dekhna bhi ek seekh hai.

## Verification matlab kya hai

Sirf "200 OK" aana hi saboot nahi hai. Har task ke neeche do tarah ke
saboot diye hain:

**Browser side (Developer Tools — F12 dabakar kholo):**

- Response JSON ke andar ke fields (jaise `protected_by`, `visits`).
- **Network tab** — button dabane ke baad list me API call dikhegi. Us par
  click karke check karo: **Status** (200/401/410), Request URL aur Method,
  **Headers** tab me Request Headers (Authorization/Cookie gaya ya nahi)
  aur Response Headers (Set-Cookie aaya ya nahi), aur **Preview/Response**
  tab me server ka JSON jawab — woh page par dikhe jawab se match hona
  chahiye.
- **Application tab → Storage → Cookies → server ka address** — cookie ka
  naam, value aur expiry time wahan saaf dikhta hai.
- **jwt.io** — JWT ko wahan paste karke uske andar ka data padh sakte ho.

**Server side (server wale computer par `services/panda` folder kholo aur
yeh files kholkar dekho — saari files isi folder ke andar banti hain):**

- `services/panda/cookie_sessions.txt` — cookie sessions ki lines
  (Task 7, 8, 15). Apne session id wali line dhundho.
- `services/panda/token_sessions.txt` — token sessions ki lines
  (Task 10–12, 16). Apne token wali line dhundho.
- `services/panda/data.txt` — woh khazana jo Task 15, 16, 17 kholte hain.
- `services/panda/userdatabase.txt` — login ke users yahi file se match
  hote hain (Task 13, 14).

Expiry wale saboot khaas taur par diye hain: session **600 seconds** baad
410 deta hai aur file se line hat jati hai; JWT **180 seconds** baad 401
deta hai. Aur teeno protected darwaze alag hain — galat chaabi doge toh
`unknown_token` / `malformed_token` jaise error aayenge; woh error hi
saboot hai ki suraksha kaam kar rahi hai.

## Saare 17 tasks ek nazar me

| Task | API | Kya seekhoge |
|------|-----|--------------|
| 1 | `GET /public-api` | Bina login ke khula API |
| 2 | `/echo` (GET/POST/PUT/PATCH/DELETE) | Request ke saare hisse |
| 3 | `GET /cookies/counter` | Cookie jo har baar badhti hai (30 din) |
| 4 | `GET /cookies/counter-expiring` | Random chhoti life wali cookie |
| 5 | `GET /cookies/ensure-preference` | Cookie ka hona pakka karna |
| 6 | `GET /cookies/action` | Cookie create / delete karna |
| 7 | `GET /sessions/create` | Server-side session banana |
| 8 | `GET /sessions/data` | Cookie se apna data wapas lena |
| 9 | `GET /tokens/generate` | Sirf random token (store nahi hota) |
| 10 | `GET /token-sessions/create` | Token ke saath data store karna |
| 11 | `GET /token-sessions/data-by-url` | Token URL me bhejna |
| 12 | `GET /token-sessions/data-by-header` | Token header me bhejna |
| 13 | `POST /auth/login` | Login karke JWT lena |
| 14 | `GET /auth/profile` | JWT se profile (password kabhi nahi) |
| 15 | `GET /protected/by-cookie-session` | Khazana, cookie session ki chaabi se |
| 16 | `GET /protected/by-uuid-token` | Wahi khazana, UUID token ki chaabi se |
| 17 | `GET /protected/by-jwt` | Wahi khazana, JWT ki chaabi se |

Tasks ko isi order me karna — aage ke tasks peeche ke tasks par nirbhar
hain (jaise Task 8 ke liye pehle Task 7, Task 14 ke liye pehle Task 13).

## "Failed to fetch" aaye toh ghabrana mat

Agar button dabane par jawab ki jagah **Failed to fetch** aaye, toh aksar
wajah browser ki **CORS** security hoti hai — woh is page ko dusre address
ke server ka jawab padhne se rok ti hai. GET wali requests server tak
phir bhi pahunch jaati hain (cookie set ho jati hai, file me line ban jati
hai). Aise me:

1. Usi task ka **"Browser me seedha kholo"** link use karo, ya
2. Wahi API **Postman** se try karo, aur
3. **Verification** wale steps se confirm karo ki kaam hua ya nahi.

## Postman se kab karein

Jis task par "Best: Postman" ya "Best: Isi page se / Postman" likha hai,
wahan header ya JSON body bhejna padta hai — woh browser ke address bar se
nahi ho sakta. Postman me wahi URL, wahi method, wahi headers aur wahi
body daalo jo page ke fetch JSON me dikh raha hai — dono ka kaam ek hi hai,
page bas use dikha bhi deta hai aur ek click me bhej bhi deta hai.
