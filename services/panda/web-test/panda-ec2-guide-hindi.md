# Panda Server on EC2 - Complete Setup aur Testing Guide

Is guide me hum zero se shuru karke AWS EC2 par ek Ubuntu instance banayenge, us par Panda server chalayenge, aur phir Panda ki saari 17 APIs ko do tareekon se test karenge: pehle browser me web test page se, phir Postman se. Har step bilkul order me hai aur har command samjhaya gaya hai. Koi step skip nahi kiya gaya hai, taaki ek complete beginner bhi aaram se follow kar sake.

## Hum kya-kya karenge, sahi order me

1. AWS par Ubuntu EC2 instance banayenge, sahi security group settings ke saath.

2. Browser se instance me connect karenge - EC2 Instance Connect ke through.

3. Server ko jo kuch chahiye woh install karenge, Panda ka code clone karenge, aur server start karenge.

4. Security group me port 5000 kholenge, taaki humara apna computer server tak pahunch sake.

5. Apne local browser se web test page kholenge aur wahan API tasks karenge.

6. Unhi APIs ko Postman se test karenge, cookie aur session wali APIs ke saath bhi.

## Shuru karne se pehle - kya kya chahiye

- Ek AWS account (aws.amazon.com par bana hua).

- Ek web browser (is guide me Chrome use hua hai).

- Apne computer par Postman install kiya hua (postman.com se free milta hai) - Part G me lagega.

- Koi coding knowledge nahi chahiye. Bas commands copy karne hain aur steps follow karne hain.

## PART A - EC2 instance banana

### Step A1 - EC2 dashboard kholo

aws.amazon.com par AWS Console me sign in karo. Upar search box me EC2 type karo aur EC2 Dashboard kholo. Upar right corner me region ka naam dekho (jaise N. Virginia) - tumhara instance usi region me rahega, isiliye yaad rakho. Agar baad me instance na mile, toh aksar wajah galat region hoti hai.

### Step A2 - Instance banana shuru karo

Orange colour ke Launch instance button par click karo.

### Step A3 - Instance ka naam do

Name wale field me likho: panda-server. Naam sirf tumhare liye ek label hai, lekin saaf naam rakhne se baad me list me instance dhundhna aasan hota hai.

### Step A4 - Operating system ki image (AMI) choose karo

Application and OS Images (Amazon Machine Image) wale section me Ubuntu par click karo, aur Ubuntu Server 24.04 LTS select karo. AMI ek ready-made disk image hoti hai - usme operating system pehle se install hota hai. Hum Ubuntu isiliye choose kar rahe hain kyunki is guide ke saare commands Ubuntu ke commands hain (apt package manager), aur Panda ki apni setup guide bhi Ubuntu ke liye likhi hai. Dhyan do ki architecture 64-bit (x86) ho.

### Step A5 - Instance type choose karo

t2.micro ya t3.micro select karo. Instance type matlab machine ka size - kitne CPU aur kitni memory milegi. Panda jaise learning server ke liye yeh chhote types bahut hain, aur t2.micro free-tier eligible bhi hai.

### Step A6 - Key pair banao

Key pair (login) wale section me Create new key pair par click karo. Naam do panda-key, Type RSA rakho aur format .pem rakho, phir Create key pair dabao. Ek file download hogi - panda-key.pem. Use safe jagah rakho aur kisi ke saath share mat karo.

Yeh file hai kya? Yeh ek key pair ka private hissa hai. Public hissa server par rehta hai, aur jiske paas tumhari .pem file hai, woh terminal se SSH karke tum bankar login kar sakta hai. Is guide me hum EC2 Instance Connect se connect karenge (Part B), jisme is file ki zaroorat nahi padti - lekin ise banana standard practice hai, aur kabhi seedha SSH karna pada toh yahi file lagegi.

### Step A7 - Network settings: security group

Yeh creation ka sabse important hissa hai, isiliye aaram se padho.

Security group ek virtual firewall hai jo instance ke saamne khada rehta hai. Yeh inbound rules ki ek list hai. Har rule kehta hai: is port par, in addresses se aane wala traffic andar aa sakta hai. Jo traffic kisi rule se match nahi karta, woh block ho jata hai. Outbound traffic (server ka khud internet par jana, jaise software download karna) default me allowed hota hai.

Network settings me Create security group choose karo. Uska naam panda-sg jaisa kuch do. Ab pehla rule set karo:

- Type: SSH

- Port: 22 (SSH choose karte hi khud bhar jata hai)

- Source: Anywhere-IPv4 (0.0.0.0/0)

Port 22 woh darwaza hai jisse remote login (SSH) hota hai. EC2 Instance Connect bhi isi darwaze se andar aata hai, isiliye connect karne se pehle is rule ka hona zaroori hai. Source batata hai ki darwaze par kaun dastak de sakta hai: Anywhere (0.0.0.0/0) matlab internet par koi bhi address. Isse surakshit choice hai My IP - usme sirf tumhara current internet address allowed hota hai. My IP use kar sakte ho, lekin yaad rakho ki ghar ka IP badal sakta hai, aur tab rule edit karna padega. Is learning server ke liye hum Anywhere use kar rahe hain, aur Part E me iska risk imaandari se samjhaya gaya hai.

Panda wala port hum abhi NAHI khol rahe hain. Port 5000 Part E me kholenge, server chalne ke baad - taaki tumhe saaf samajh aaye ki har khula darwaza kis kaam ke liye hai.

### Step A8 - Storage

Configure storage ko 8 GiB, gp3 hi rehne do. Yeh instance ki disk hai. Is project ke liye 8 GiB bahut hai.

### Step A9 - Launch karo

Right side ke Summary box ko check karo aur Launch instance par click karo. Phir left menu me Instances par jao. Ek-do minute wait karo jab tak Instance state Running na ho jaye aur Status check me 2/2 checks passed na dikhe.

### Step A10 - Public address note kar lo

Apne instance par click karo aur Details tab me dekho: Public IPv4 address (kuch aisa hoga - 54.123.45.67). Ise likh lo. Yahi woh address hai jise tumhara browser aur Postman call karega. Ek baat yaad rakho: agar instance ko stop karke phir start karoge, toh AWS aam taur par naya public address deta hai - har restart ke baad address dobara check karna.

## PART B - Instance me connect karna (EC2 Instance Connect)

EC2 instance me ghusne ke kai tareeke hain. Sabse aasan tareeke me na koi software chahiye, na key file - AWS khud browser me ek terminal khol deta hai. Is feature ka sahi naam hai EC2 Instance Connect.

B1. EC2 console me Instances kholo aur panda-server ke checkbox ko tick karo.

B2. Upar Connect button par click karo.

B3. EC2 Instance Connect wala tab choose karo.

B4. Username wale field me ubuntu hona chahiye. Ubuntu images par standard user yahi hota hai.

B5. Connect par click karo. Ek naye tab me kaala terminal khul jayega.

B6. Kaam ho gaya, iski pehchan yeh prompt hai:

```
ubuntu@ip-172-31-20-15:~$
```

Ab se jo bhi command tum is terminal me type karoge, woh EC2 machine par chalegi, tumhare apne computer par nahi. Jab is guide me 'server par' kaha jayega, uska matlab hoga - isi terminal me (ya us machine ke services/panda folder me).

## PART C - Server ko taiyaar karna (har command samjhaya gaya hai)

Panda ko Python aur Git chahiye. Fresh Ubuntu me inme se kuch pehle se hota hai aur kuch nahi hota. Isiliye hum pehle system ko update karenge, phir check karenge, aur phir sab kuch ek hi command me install kar denge - uske baad kuch missing reh hi nahi sakta.

### Step C1 - Software ki list refresh karo

```
sudo apt update
```

Yeh kya karta hai: apt Ubuntu ka package manager hai - woh tool jo software install karta hai. update use available software aur unke versions ki sabse nayi list download karwata hai, taaki baad ke installs ko current packages milein. sudo ka matlab hai 'yeh kaam administrator bankar karo' - system badalne ke liye woh power chahiye hoti hai, aur yahan apt koi password nahi mangega kyunki ubuntu user ko sudo ki permission pehle se mili hoti hai.

### Step C2 - Aaye hue updates install karo

```
sudo apt upgrade -y
```

Yeh kya karta hai: machine par pehle se maujood har cheez ke naye versions install kar deta hai (security fixes ke saath). -y ka matlab hai 'har sawaal ka jawab yes' - taaki command beech me ruk kar poochhe nahi. Isme do-teen minute lag sakte hain.

### Step C3 - Check karo ki kya pehle se maujood hai

```
python3 --version
git --version
pip3 --version
```

Har line ek tool se uska version print karwati hai. Version number dikha, matlab tool maujood hai. 'command not found' aaya, matlab woh tool missing hai. Fresh Ubuntu me python3 aam taur par hota hai, lekin pip, venv support aur git aksar missing hote hain. Fikar mat karo - agla step teeno ko ek saath install kar dega.

### Step C4 - Panda ko jo kuch chahiye, sab install karo

```
sudo apt install -y git python3 python3-pip python3-venv curl
```

Har package kis kaam ka hai:

- git - GitHub se project ka code download karne ke liye (Part D).

- python3 - woh language jisme Panda likha hai; server isi par chalta hai.

- python3-pip - pip Python ki libraries install karta hai (humare case me Flask).

- python3-venv - Python ko virtual environment banane ki taakat deta hai. Yeh zyadatar fresh Ubuntu systems me missing hota hai, aur ise skip karne par woh mashhoor 'ensurepip is not available' wala error aata hai.

- curl - terminal se APIs test karne ka chhota sa tool; pehle server test me yahi lagega.

Agar koi package pehle se install hai, toh apt use aaram se skip kar deta hai - yeh command chalana dono haal me safe hai. Iske baad Step C3 wale teeno --version checks dobara chalao aur confirm karo ki ab teeno ke versions dikh rahe hain.

## PART D - Code clone karna aur Panda server chalana

### Step D1 - Project download karo (clone)

```
git clone https://github.com/sharathchandra04/fullstackfordevops.git
```

Yeh kya karta hai: git poore project ko GitHub se is machine par copy kar deta hai. Isi copy karne ko clone karna kehte hain. Tumhare home folder me fullstackfordevops naam ka ek naya folder ban jayega, jiske andar poora code hoga.

### Step D2 - Panda folder ke andar jao

```
cd fullstackfordevops/services/panda
```

cd ka matlab hai change directory - us folder ke andar chale jao. Panda ka saara kaam services/panda ke andar hota hai: server ka code, uski data files, aur woh session files jo APIs banati hain - sab yahi hain.

### Step D3 - Files dekho

```
ls
```

ls folder ki list dikhata hai. Tumhe yeh dikhna chahiye: wsgi.py (woh file jo server start karti hai), requirements.txt (un Python libraries ki list jo Panda ko chahiye), app folder (code), data.txt aur userdatabase.txt (data files jo kuch APIs use karti hain), aur web-test folder (Part F wale practice pages).

### Step D4 - Virtual environment banao

```
python3 -m venv venv
```

Yeh kya karta hai: ek virtual environment banata hai - isi folder ke andar venv naam ka ek private dabba, jisme is project ki Python libraries rahengi. Dabbe ke andar ki libraries dusre projects ki libraries se ya system ke Python se takra nahi sakti. Professional Python kaam hamesha aise hi hota hai.

### Step D5 - Virtual environment ko activate karo

```
source venv/bin/activate
```

Yeh kya karta hai: tumhara terminal dabbe ke andar chala jata hai. Saboot: tumhare prompt ke shuru me (venv) likha aa jayega. Jab tak (venv) dikh raha hai, python aur pip ka matlab hai dabbe wali copies. Ek baat pakki yaad rakho: jab bhi naya terminal kholo, pehle Panda folder me cd karo aur yeh command dobara chalao, tabhi kaam shuru karo.

### Step D6 - Panda ki libraries install karo

```
pip install -r requirements.txt
```

Yeh kya karta hai: pip requirements.txt ko padhta hai - yeh project ki shopping list hai - aur us par likhi har cheez ko virtual environment me install kar deta hai. Panda ki list chhoti si hai: Flask (woh web framework jis par server bana hai) aur gunicorn (production-style server runner; is guide me iski zaroorat nahi padegi, lekin list ke saath install ho jata hai). Confirm karne ke liye pip list chalao - Flask dikhna chahiye.

### Step D7 - Server start karo

```
python wsgi.py
```

Yeh kya karta hai: Panda server ko chalu kar deta hai. Tumhe aisi lines dikhengi: 'Running on all addresses (0.0.0.0)' aur 'Running on http://127.0.0.1:5000'. Server ab port 5000 par sun raha hai. Do baatein samajh lo: yeh terminal ab busy hai - yeh server ka hai, isme commands mat type karo; aur agar yeh terminal band hua ya tumne Ctrl+C dabaya, toh server band ho jayega.

### Step D8 - Pehla test, server par hi

Ek dusra EC2 Instance Connect tab kholo (Part B dobara), aur usme yeh chalao:

```
curl http://localhost:5000/public-api
```

curl terminal se API ko call karta hai. Tumhe yeh jawab milna chahiye:

```
{
  "message": "Hi, I'm a public API. You can call me
              without any authentication.",
  "service": "panda",
  "endpoint": "/public-api",
  "authentication_required": false
}
```

Yeh test isiliye zaroori hai: yeh saabit karta hai ki server khud bilkul theek chal raha hai, localhost address par - jiska matlab hai 'yahi machine'. Agar yeh chale aur baad me tumhara computer server tak na pahunch paye, toh dikkat server me kabhi nahi hoti - dikkat network ke darwaze me hoti hai, jo Part E theek karega.

### Step D9 - Server ko background me chalao (recommended)

Jo server terminal band karne se mar jaye, woh pareshaani hai. Pehle terminal me wapas jao, Ctrl+C dabakar server roko, aur phir use is tareeke se start karo:

```
nohup python wsgi.py > panda.log 2>&1 &
```

Har hisse ka matlab: nohup = mai logout kar dun ya terminal band kar dun, phir bhi chalte raho. python wsgi.py = wahi server start jo pehle kiya tha. > panda.log = server ka output screen ki jagah panda.log naam ki file me likho. 2>&1 = error messages ko bhi usi file me bhejo (errors ko 'stream 2' kehte hain, normal output ko 'stream 1'). & = background me chalao, taaki terminal tumhare commands ke liye khaali rahe.

Zinda hai ya nahi, aise check karo: cat panda.log chalao ('Running on' wali lines dikhni chahiye) aur Step D8 wala curl test dobara chalao. Baad me server band karna ho toh yeh chalana:

```
pkill -f wsgi.py
```

## PART E - Security group me port 5000 kholo

Is waqt server chal raha hai, lekin usse sirf server khud baat kar sakta hai. Agar tum apne computer se try karoge, toh request load hoti rahegi aur aakhir me time out ho jayegi. Kuch toota nahi hai: security group me port 5000 ka darwaza hi nahi hai, aur jo traffic kisi rule se match nahi karta, woh chup-chaap gira diya jata hai. Ab woh darwaza kholte hain.

E1. AWS Console me EC2, phir Instances me jao, aur apne panda-server instance par click karo.

E2. Instance ki details ke neeche Security tab kholo.

E3. Security groups ke neeche ek naam dikhega, jaise sg-0abc123def - us par click karo.

E4. Inbound rules tab kholo aur Edit inbound rules par click karo.

E5. Add rule par click karo aur nayi row me yeh bharo: Type = Custom TCP, Port range = 5000, Source = Anywhere-IPv4 (0.0.0.0/0).

E6. Save rules dabao. Badlav turant lagu ho jata hai - koi restart nahi chahiye.

Ab tumhare security group me theek do inbound rules hain, aur dono ke hone ki wajah saaf hai:

- Port 22 (SSH), Anywhere se - login wala darwaza: EC2 Instance Connect aur SSH isi se aate hain.

- Port 5000 (Custom TCP), Anywhere se - Panda wala darwaza: tumhara browser aur Postman server tak isi se pahunchte hain.

Ek imaandari wali warning: Anywhere (0.0.0.0/0) ka matlab hai ki internet par koi bhi computer in darwazon par dastak de sakta hai. Demo data ke saath ek chhoti si learning session ke liye yeh theek hai, aur is guide me yahi use hua hai. Asli kaam me dono rules par source My IP rakhte hain, aur practice instance ko chalta hua kabhi nahi chhodte - Part I dekho.

## PART F - Web test page se test karo (apne local browser se)

Panda ke saath uski apni practice page aati hai: 17 tasks, har API ke liye ek, har ek ke saath ek button. Aur khaas baat - yeh page server khud serve karta hai. Woh detail kyun important hai, abhi samajh aayega.

F1. Apne computer par browser kholo aur is address par jao:

```
http://<PUBLIC-IP>:5000/web-test
```

<PUBLIC-IP> ki jagah Step A10 me note kiya hua address daalo. Page ke English version ke liye address hai: http://<PUBLIC-IP>:5000/web-test/english.

F2. Page ke sabse upar Base URL wale box ko dekho: usme server ka address apne aap bhara hua milega. Aisa isiliye hai kyunki page server se hi aayi hai.

Yeh page bina error ke kyun chalti hai? Browser ka ek rule hai: koi page sirf usi address ke jawab padh sakti hai jahan se woh khud aayi ho (ise same-origin rule kehte hain; ise todne par woh mashhoor CORS errors aate hain). Kyunki page Panda serve karta hai, page aur APIs ek hi address par rehte hain - isiliye har button chalta hai, har jawab dikhta hai, aur cookies bhi bilkul waise hi behave karti hain jaisa lessons me bataya gaya hai. Yahi wajah hai ki download ki hui HTML file ko seedha kholne (file:// address) par CORS errors aate hain - page ko hamesha server ke through hi kholo.

F3. Tasks ko order me karo, 1 se 17 tak. Kuch tasks peeche wale tasks par nirbhar hain: Task 8 ke liye Task 7 ka session chahiye, Task 14 ke liye Task 13 ka login, aur isi tarah aage bhi.

F4. Har card par button ke bagal me jo JSON dikhta hai, wahi exact request hai jo button bhejega - click karne se pehle use padho. Jo inputs tum bharoge (data, token, password), JSON unke saath live update hota hai.

F5. Page tumhare liye do cheezein khud yaad rakhta hai: Task 10 ka UUID token Tasks 11, 12 aur 16 me apne aap bhar jata hai, aur Task 13 ka JWT Tasks 14 aur 17 me.

F6. Har task ke baad uski Verification list follow karo. Poori detail page par hi di hai; short me woh teen jagah hain: page par aaya hua jawab, browser ke Developer Tools (F12 - Network tab me call, uska status aur headers, aur Application, phir Storage, phir Cookies me rakhi hui cookies), aur server ki woh files jo services/panda ke andar hain (cookie_sessions.txt, token_sessions.txt, userdatabase.txt, data.txt).

## PART G - Postman se test karo (saari 17 APIs)

### Pehle, Postman ke baare me chaar baatein

Postman APIs ko bina browser ke call karne ka tool hai. Is part ki har request ka ek hi rhythm hai: method choose karo (GET, POST, ...), URL paste karo, agar API ko body ya headers chahiye toh sirf wohi bharo, Send dabao, aur neeche Status aur jawab ka Body padho. Neeche diye saare URLs http://<PUBLIC-IP>:5000 se shuru hote hain - Step A10 wala apne instance ka address use karna.

- JSON body: jo requests JSON bhejti hain, unme Body tab kholo, raw choose karo, format wale dropdown ko (pehle Text likha hota hai) JSON par set karo, aur JSON paste kar do.

- Headers: jo request header me token le jaati hai, usme Headers tab kholo aur ek row add karo: Key = Authorization, Value = Bearer <token>.

- Cookies - yeh sabse important hai: Postman ke paas bhi ek cookie jar hota hai, bilkul browser ki tarah. Jab koi response cookie set karta hai, Postman use us address ke liye save kar leta hai aur baad ki requests me khud saath bhej deta hai. Kya save hua hai, yeh dekhne ke liye Cookies par click karo (request tab ke upar right side me hota hai) - ek window khulegi jisme har domain ki cookies dikhengi; tumhare server ka IP hi wahan domain hai. Wahan cookie ko haath se edit ya delete bhi kar sakte ho - Part G me hum iska test ke taur par istemal karenge.

- Cookie haath se bhejna: agar kabhi yeh prove karna ho ki chaabi cookie hi hai, toh uski jagah ek header row add kar do: Key = Cookie, Value = session_id=<tumhari value>. Postman theek wahi bhejega.

### Group 1 - Basics

API 1 - GET /public-api. Na body, na headers, na login. Send karo. Status 200 aur public message wala JSON aana chahiye (wahi jawab jo Step D8 me mila tha, bas is baar internet ke through aaya hai).

API 2 - /echo (saare methods). Pehle GET ke roop me bhejo aur URL me query jod do: /echo?animal=panda - jawab me tumhara method, tumhari query values, tumhare headers aur tumhari cookies aaine ki tarah wapas dikhengi. Phir method ko POST karo, JSON body {"message": "hello"} add karo (Body, raw, JSON) aur Send karo - wahi JSON jawab ke body field ke andar dikhega. Isi tarah PUT, PATCH aur DELETE bhi try karo; method field badalte hue dekho. Echo ek aaina hai: jo bhejte ho, use aata hua dekh sakte ho.

### Group 2 - Cookies (server tumhare browser ko yaad rakhta hai)

In chaar APIs ke liye Postman ki Cookies window khuli rakho aur har Send ke baad use dekho - saboot wahi rehta hai.

API 3 - GET /cookies/counter. Teen baar Send karo. Jawab ki visits value 1, 2, 3 chadhti jayegi. Cookies window me apne server ke IP ke liye save hui visits cookie dhundho: uski value aakhiri jawab se match karti hai, aur uski expiry aaj se lagbhag 30 din baad ki hai. Server tumhe yaad nahi rakhta - tumhari apni cookie use batati hai ki tum kahan chhode the.

API 4 - GET /cookies/counter-expiring. Wahi idea, dusri cookie: visits_short. Iski expiry sirf 1 se 5 minute door hoti hai, aur exact lifetime har call par dobara random hoti hai - do baar Send karke expiry aur jawab ke max_age_seconds ko compare karo. Uske expire hone ka wait karke phir Send karo: count phir 1 se shuru hoga, kyunki tumhari taraf se ab koi cookie ja hi nahi rahi.

API 5 - GET /cookies/ensure-preference. Pehla Send preference naam ki cookie jodta hai, jiski value movie_gossip hai - jar me check karo. Dobara Send karo: jawab kahega ki cookie pehle se sahi thi, isiliye kuch nahi badla. Ab asli test: Cookies window me us cookie ki value badalkar kuch aur kar do (jaise sports), save karo, aur phir Send karo - server galat value ko pehchan kar use wapas movie_gossip kar dega.

API 6 - GET /cookies/action?action=create. Jar me ek bilkul nayi cookie aa jayegi, jiska naam treat_ se shuru hone wala koi random naam hoga. Phir GET /cookies/action?action=delete call karo: tumhari cookies me se ek random cookie delete ho jayegi - jar ko pehle aur baad me compare karo, aur jawab me padho ki kaunsi cookie hatayi gayi.

### Group 3 - Sessions (data server par rehta hai, cookie sirf ID le jaati hai)

API 7 - GET /sessions/create?data=my secret data. Send karo. Jawab me ek session id dikhega - koi random jaanwar aur number, jaise cat42 - aur Postman ke jar me session_id naam ki cookie aa jayegi, jiski value theek wahi hogi. Ab server par verify karo: EC2 terminal me, services/panda ke andar, yeh chalao: cat cookie_sessions.txt - tumhari line wahan hogi: id, tumhara data, aur expiry time. Data cookie me hokar tumhare paas wapas nahi aaya; sirf id aaya.

```
cat cookie_sessions.txt
```

API 8 - GET /sessions/data. Sirf Send karo - Postman tumhari session_id cookie khud saath laga deta hai, aur API 7 wala data wapas aa jata hai. Cookie hi chaabi hai, iske do saboot: (1) Cookies window me session_id cookie delete karke dobara Send karo - data gayab, uski jagah error aayega; (2) cookie ko haath se bhejo - Headers, Key = Cookie, Value = session_id=cat42 (apni asli id use karna) - data wapas aa jayega. Expiry test: ek session 600 seconds (10 minute) jeeta hai. Uske baad yeh API 410 Gone jawab deti hai, aur cookie_sessions.txt se tumhari line hat chuki hoti hai - file dobara check karo.

### Group 4 - Tokens (chaabi tum khud le jaate ho)

API 9 - GET /tokens/generate. Har Send par ek fresh UUID milta hai - ek lamba random token, jaise 550e8400-e29b-41d4-a716-446655440000. Important baat: yeh token kahin store nahi hota - server par dono session files check karo, yeh dono me nahi milega. Yeh sirf ek random number hai; akele isse kuch nahi khulta. Agli API iski kaam-ki-hai version hai.

API 10 - GET /token-sessions/create?data=token data. Send karo aur jawab se token copy kar lo - aage ki teen APIs me yahi paste karna hai. Server check: services/panda ke andar cat token_sessions.txt chalao - tumhare token ke saath tumhara data dikhega. Sessions ki tarah, token session bhi 600 seconds jeeta hai.

```
cat token_sessions.txt
```

API 11 - GET /token-sessions/data-by-url?token=<apna token paste karo>. Tumhara data wapas aa jayega. Token URL ke andar saaf dikhta hua safar karta hai - aasan hai, lekin dikhai dene wala hai: yeh browser history aur server logs me reh jata hai. Ab token ka ek character badal kar dobara Send karo: data nahi milega, error aayega. Chaabi token hi hai; uski nakal chaabi nahi hai.

API 12 - GET /token-sessions/data-by-header. Wahi data, saaf-suthra transport. Headers tab: Key = Authorization, Value = Bearer <tumhara token> (pehle Bearer shabd, phir ek space, phir token). Send karo - wahi data wapas aayega, aur URL me koi secret nahi hoga. Galat ya missing token par 401 aayega.

### Group 5 - Login aur JWT (ek signed token jo apna saboot khud rakhta hai)

API 13 - POST /auth/login. Method ko POST set karo. Body, raw, JSON me yeh bhejo:

```
{"username": "arjun", "password": "arjun123"}
```

Send karo. Jawab me ek JWT milega - dots se jude teen hisson wala ek lamba token. Use copy kar lo; agli API me yahi lagega. Password kahan check hua? Server par rakhi services/panda/userdatabase.txt file ke against - use kholkar dekho, teen demo users hain (arjun, priya, rohan, har ek apne password ke saath). Ek baar galat password bhejo aur 401 dekho. Ek optional lekin aankhein khol dene wala kaam: JWT ko browser me jwt.io par paste karo - uske andar ka username aur expiry time tum saaf padh sakte ho. JWT ko koi bhi padh sakta hai; badal koi nahi sakta, kyunki teesra hissa uska signature hai.

API 14 - GET /auth/profile. Headers: Authorization = Bearer <tumhara JWT>. Send karo - tumhari profile wapas aayegi: first name, last name, address, city, hobbies. Gaur se dekho: password jawab me kabhi nahi hota. Do test aur karo: header bilkul hata kar Send karo (401 - token nahi, entry nahi), aur 180 seconds (3 minute) ruk kar wahi token phir bhejo - phir 401, kyunki JWT apni expiry apne andar rakhta hai aur yeh wali khatam ho chuki hai. Fresh token ke liye dobara login karo (API 13). Ek baat notice karo jo server ne NAHI ki: usne tumhare tokens ki koi list nahi rakhi - usne token ke signature aur expiry ko token se hi verify kiya.

### Group 6 - Protected data (ek khazana, teen alag darwaze)

APIs 15, 16 aur 17 teeno ek hi khazane ki rakhwali karti hain: server par services/panda/data.txt ke andar ki details (ek vault ka naam, ek launch code, khazane ki jagah, aur bhi bahut kuch - file ko server par kholkar khud dekho). Har API ek alag chaabi maangti hai, aur jawab me hamesha ek protected_by field hota hai jo batata hai ki kis guard ne tumhe andar aane diya. Sahi chaabi na ho toh har ek 401 jawab deti hai, saath me how_to_get_access ka hint - aur data kabhi shamil nahi hota.

API 15 - GET /protected/by-cookie-session (chaabi: cookie session). Pehle Postman me API 7 karo, taaki tumhare jar me session_id cookie ho. Phir is API ko Send karo: khazana khul jayega, protected_by me cookie session ka naam aayega. Ab Cookies window me session_id cookie delete karo aur dobara Send karo: 401, koi data nahi. Wahi API, wahi Postman - fark sirf cookie ka hai.

API 16 - GET /protected/by-uuid-token?token=<API 10 wala token>. API 10 ke UUID token ke saath Send karo: khazana khulega, protected_by me UUID token ka naam aayega. Ab ulta test karo: URL me JWT (API 13 wala) daal do - jawab me error aayega unknown_token. Yeh darwaza dusri chaabi ki shakal hi nahi pehchanta.

API 17 - GET /protected/by-jwt (chaabi: header me JWT). Headers: Authorization = Bearer <API 13 wala JWT>. Send karo: khazana khulega, protected_by me JWT ka naam aayega. Ulta test: Bearer ki jagah UUID token (API 10 wala) daal do - error aayega malformed_token, kyunki UUID JWT ki shakal ka hota hi nahi.

Poore group ka sabak: data kabhi nahi badla aur server kabhi nahi badla - badli sirf chaabi. Ek asli system bhi apna guard aise hi choose karta hai, har darwaze ke hisaab se.

## PART H - Troubleshooting

- Postman ya browser load hota rahe, phir time out ho jaye: security group me port 5000 khula nahi hai (Part E karo), ya stop/start ke baad instance ka public IP badal gaya hai (Step A10 dobara check karo). Yaad rakho, Postman ki saved cookies bhi purane IP ki hoti hain.

- Connection refused: server chal nahi raha. Server par cat panda.log check karo, aur use dobara start karo (Part D, Steps D5 aur D7/D9).

- API 14, 15, 16 ya 17 par 401: chaabi missing hai, galat hai, ya expire ho gayi hai. JWT 180 seconds jeeta hai; sessions aur token sessions 600 seconds. Create ya login wala step dobara karo aur fresh chaabi use karo.

- Postman me cookie APIs ajeeb behave karein: Cookies window kholo. Cookie wahan hai? Kya woh usi IP ke neeche save hai jise tum call kar rahe ho? Kya woh expire ho gayi?

- venv banate waqt 'ensurepip is not available': python3-venv missing hai. sudo apt install -y python3-venv chalao, phir Step D4 dobara karo.

- Server start karte waqt 'Address already in use' / port 5000 busy: ek purana server abhi bhi chal raha hai. Use pkill -f wsgi.py se roko, phir dobara start karo.

- Web test page 'Failed to fetch' dikhaye: tumne page ko file ke roop me khola hai (file://...) server ke through nahi. Part F wale addresses use karo - http://<PUBLIC-IP>:5000/web-test - taaki page aur APIs ek hi origin par hon.

## PART I - Theek se band karo (yeh part skip mat karna)

I1. Panda server band karo: EC2 terminal me pkill -f wsgi.py chalao (ya jahan server foreground me chal raha hai, wahan Ctrl+C dabao).

I2. Paise band karo: EC2 instance jitni der chalta hai, utni der ka bill banta hai, chahe use koi use kare ya na kare. EC2 console me instance select karo, phir Instance state me: agar baad me continue karna hai toh Stop instance choose karo (disk aur files bach jayengi; agli start par naya public IP milega), ya experiment khatam ho gaya hai toh Terminate instance (machine hamesha ke liye delete ho jayegi).

Ab tumhe poora circle samajh aa gaya hai: cloud par machine banana, usme ghusna, use taiyaar karna, us par ek asli web server chalana, theek utne hi darwaze kholna jitne zaroori hain, aur uski APIs ko professional tareeke se test karna - browser me bhi aur Postman me bhi. Yahi ek DevOps engineer ka roz ka kaam hai.
