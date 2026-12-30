# 🌡️ HeatWise – încălzire inteligentă și hibridă pentru Home Assistant

[![Deschide Home Assistant și arată acest repository în HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=RazvanR1&repository=HeatWise&category=integration)
![Version](https://img.shields.io/badge/version-1.8.0-blue)
[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://hacs.xyz/)
![Local only](https://img.shields.io/badge/cloud-none-success)
[![Tests](https://github.com/RazvanR1/HeatWise/actions/workflows/tests.yml/badge.svg)](https://github.com/RazvanR1/HeatWise/actions/workflows/tests.yml)
[![Installs](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FRazvanR1%2FHeatWise%2Fstats%2Fbadge-installs.json)](https://analytics.home-assistant.io/custom_integrations.json)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-support-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/razvanr1)
[![Revolut](https://img.shields.io/badge/Revolut-support-191C1F?logo=revolut&logoColor=white)](https://revolut.me/mirceah6ec)

**HeatWise conduce toată încălzirea ca pe un singur sistem și decide și _cu ce_ încălzește.** Multe
case au mai multe surse de căldură: centrală pe gaz, capete termostatice și aere condiționate care pot
încălzi. Într-o zi blândă HeatWise încălzește camerele cu AC-urile și lasă centrala să stea; când se
face frig sau gazul e mai ieftin, predă din nou centralei. Merge cu orice termostat, cap termostatic
sau AC pe care îl vede Home Assistant, și totul rulează local.

> 🌐 **Site și demo live: [razvanr1.github.io/HeatWise](https://razvanr1.github.io/HeatWise/?lang=ro)**
>
> 🇬🇧 [English version](README.md)

![Panoul HeatWise](docs/screenshots/panel-ro.png)

---

## Ce face

| | |
|---|---|
| 💸 **Alege sursa cea mai ieftină** | Îi dai prețul la gaz și la curent (valori fixe sau orice senzor de preț) și compară gazul cu eficiența AC-ului la temperatura de afară. Fără prețuri, comută la un prag de temperatură ales de tine. |
| ❄️ **Folosește AC-urile cum trebuie** | Reglează fiecare AC după senzorul din **cameră**, nu după termometrul AC-ului, și oprește doar aparatele pornite de el. Dacă cineva pornește sau oprește un AC de mână, HeatWise nu se atinge de el o vreme. |
| 🔥 **Ține centrala deoparte** | Cât încălzesc AC-urile, termostatul principal coboară la temperatura „plecat”, ca gazul și curentul să nu încălzească casa în același timp. Camerele cu capete termostatice pot cere căldură de la centrală sau pot copia termostatul principal. |
| 🏠 **Știe cine e acasă** | Confort cât e cineva acasă, temperatura „plecat” când casa e goală. Întârzierea pornește doar când cineva chiar pleacă. După o zi sau mai mult de plecare (opțional) coboară casa și mai mult, și tot o încălzește când veniți spre casă. |
| 👤 **Camere pentru oamenii lor** | Legi o cameră de cei care o folosesc (fiul plecat la facultate, fiica la serviciu): camera trece pe „plecat”, pe eco când sunt aproape și se încălzește când vin spre casă doar după ei, iar restul casei urmează pe toată lumea. Panoul arată oamenii fiecărei camere și dacă sunt acasă, vin spre casă, sunt aproape sau plecați (cu distanța și zona în care sunt). |
| 📅 **Urmează programul tău** | Orice ajutor Program (Schedule) sau input boolean: pornit = confort, oprit = eco. Camerele pot avea program propriu sau urmează casa. |
| ⏰ **Cald la timp** | Învață un mic model termic al fiecărei camere – cât de puternică e încălzirea, cât de repede pierde căldură spre afară și cât durează până caloriferele încep să încălzească aerul – și pornește din timp, ca în cameră să fie deja cald când programul trece pe confort – nu o oră mai târziu. Când e frig afară pornește singur mai devreme, iar după fiecare încălzire verifică dacă a fost cald la timp și se corectează. O cameră cu AC și cap termostatic e încălzită din timp doar prin calorifer, ca să nu pornească AC-ul în zori. |
| 🛑 **Se oprește la timp** | Învață și cât de repede se răcește fiecare cameră când nu o încălzește nimic. Când confortul se termină curând și camera rămâne destul de caldă până la final (implicit cu jumătate de grad sub confort), trece mai devreme pe eco în loc să încălzească degeaba ultima jumătate de oră. Dacă se răcește mai repede decât credea, încălzește din nou. |
| 🔩 **Are grijă de capete** | Cu un senzor în cameră, ținta capului termostatic e corectată cu cât arată capul mai cald decât camera, ca să ajungă la țintă camera, nu capul. În fiecare luni la 10:00 capetele se deschid complet 5 minute, ca să nu se blocheze peste vară. O țintă pe care un aparat n-o ia după 5 încercări e semnalată, la fel bateria descărcată la orice cap, senzor sau termostat folosit de HeatWise. |
| 🌦️ **Citește prognoza** (opțional) | Cu o entitate de vreme, pornirea din timp folosește temperatura prognozată pentru ora la care începe programul, alegerea între centrală și AC se uită și la orele următoare, iar cu o temperatură de oprire încălzirea se oprește când orele următoare vor fi calde. |
| 🚗 **Încălzește când vii spre casă** | Cu senzorii de distanță din integrarea Proximity a Home Assistant ridică temperatura casei de la „plecat” la confort cât timp cineva conduce spre casă. |
| 🌬️ **Sfat de aerisire** (opțional) | Cu un senzor de umiditate afară, HeatWise compară câtă apă are aerul înăuntru și afară și îți spune când câteva minute cu geamurile deschise chiar ar usca o cameră umedă. |
| 🍄 **Contra mucegaiului** (opțional) | Cu un senzor de umiditate în cameră, după câteva ore de umiditate mare (implicit 65 %) primești un mesaj să aerisești, iar camera nu coboară sub un prag (implicit 19 °C), nici când nu e nimeni acasă. O cameră încălzită doar cu AC primește doar mesajul, ca să nu pornească clima noaptea. |
| ✋ **Respectă modificările manuale** | Schimbi un termostat de mână și modificarea rămâne cât timp alegi tu sau până la următorul pas din program. |
| 🪟 **Ferestre și zile calde** | O fereastră deschisă coboară camera la protecție la îngheț; peste o temperatură exterioară aleasă de tine, încălzirea se oprește. |
| 🌬️ **Ferestre deschise fără senzori** | Când temperatura dintr-o cameră scade brusc (implicit 0,8 °C în 10 minute – o cameră încălzită nu se răcește niciodată singură atât de repede), HeatWise presupune că e o fereastră deschisă și reduce încălzirea până se încălzește din nou camera. Folosește doar senzorii de cameră și termostatul de perete. |
| ⚡ **Priză pe centrală** (opțional) | O priză inteligentă cu măsurare pe centrală arată când arde arzătorul și cât a mers azi. |
| ⛽ **Consum și cost gaz** | Din timpul și puterea arzătorului (ventilatorul unei centrale cu modulare consumă mai mult când arde mai mult), HeatWise estimează gazul consumat azi, luna aceasta, anul acesta (m³, kWh, lei) și în total, gata pentru panoul **Energie**. Îi dai indexul contorului (de exemplu din integrarea furnizorului) sau îl scrii în panou oricând citești contorul, și învață consumul real din fiecare citire. |
| 🚿 **Apa caldă separat** | La o centrală mixtă, timpul în care arzătorul merge fără ca termostatul să ceară căldură e un duș sau un robinet. HeatWise îl numără separat, așa că costul încălzirii e chiar costul încălzirii. |
| 🔌 **Curentul AC-urilor și costul total** | Cu un senzor de putere pe fiecare AC (o priză inteligentă), numără energia și costul AC-urilor **cât încălzesc** – azi, luna aceasta, anul acesta – și le adună cu gazul pentru costul total al încălzirii. |
| ⚡ **Calorifere electrice** | Convectoarele, caloriferele cu ulei, ceramice sau cu infraroșu din spatele unui `generic_thermostat` (sau al oricărui termostat) merg ca niște capete termostatice: le pui la capetele camerei, fără centrală. HeatWise le numără energia și costul din prizele inteligente, sau din puterea nominală cât termostatul lor încălzește, le adună la costul total și în rapoarte și nu le pornește niciodată la exercițiul săptămânal al robinetelor. |
| 🔔 **Notificări** (opțional) | Pe telefon, pe Telegram sau la orice serviciu de notificare: o fereastră lăsată deschisă, un termostat, cap sau AC care nu mai răspunde un raport săptămânal duminică seara cu gazul, curentul și costul săptămânii și un raport lunar pe 1 ale lunii: gaz față de AC, costul, cât au economisit AC-urile față de încălzirea cu gaz și costul pe grad-zi față de luna dinainte. |
| 👀 **Mod doar observă** | Oprești *Control HeatWise* și îți arată ce ar face, fără să atingă vreun aparat. Ideal ca să-l încerci lângă ce ai acum. Când îl oprești (sau ștergi HeatWise), oprește și AC-urile pe care le pornise el. |
| 🧠 **Se explică** | Senzorul *Decizie* și panoul spun pe înțelesul tuturor de ce casa are temperatura pe care o are. |
| 🖥️ **Panou în bara laterală** | Casa și fiecare cameră, preseturi și temperaturi, oamenii și unde sunt, ce fac funcțiile inteligente (preîncălzire, oprire optimă, ferestre, mucegai, baterii), sursa de căldură, cât a mers arzătorul, cât costă căldura din gaz și din AC, ultimele 24 de ore, umiditatea din fiecare cameră, bateriile și jurnalul fiecărei porniri a centralei și a climelor: când a pornit, cât a mers, pentru ce, gazul sau curentul și costul. |
| 🧩 **Card pentru dashboard** | Un card HeatWise compact pentru orice dashboard: temperatura și ținta casei, ce face HeatWise, modurile, fiecare cameră și costul încălzirii azi și luna aceasta. Vine cu integrarea, fără resursă de adăugat. [Mai jos](#card-pentru-dashboard). |
| 🎙️ **Comenzi vocale** | Vorbești cu HeatWise prin Assist în toate cele nouă limbi: „pune casa pe eco”, „cât a costat încălzirea luna asta”, „cum merge încălzirea în dormitor”. Asistenții AI (OpenAI, Anthropic, Google, Ollama) primesc aceleași comenzi ca unelte. [Mai jos](#comenzi-vocale-assist). |
| 🔧 **Îți cunoaște aparatele** (opțional) | Îi spui centrala și clima din fișa tehnică sau de pe eticheta energetică – câteva cifre, fără o bază de date de modele care să se învechească – și comparația de cost și estimarea gazului folosesc randamentele tale reale. Ce lași gol primește media pentru tipul de aparat. |
| 🌍 **Nouă limbi** | Română, engleză, germană, franceză, maghiară, italiană, spaniolă, poloneză și olandeză: configurare, entități, panou, card, comenzi vocale, decizii și notificări. Urmează limba din Home Assistant sau alegi una doar pentru HeatWise. |

### Capturi

| Într-o zi blândă preiau AC-urile (temă deschisă) | Pe telefon |
|---|---|
| ![Încălzire cu AC, temă deschisă](docs/screenshots/hybrid.png) | <img src="docs/screenshots/mobile.png" width="260" alt="HeatWise pe telefon"> |

| Cardul pentru dashboard | În engleză, temă deschisă |
|---|---|
| <img src="docs/screenshots/card-ro.png" width="400" alt="Cardul HeatWise"> | <img src="docs/screenshots/card.png" width="400" alt="Cardul HeatWise în engleză"> |

<sub>Date demonstrative. Tot ce vezi rulează local în Home Assistant.</sub>

### Cum gândește

```
Citește casa ─► Decide ținta fiecărei camere ─► Alege sursa de căldură ─► Comandă aparatele
 persoane,       prezență, program,               preț gaz vs AC și          termostatul centralei,
 program,        ferestre, modificări manuale     eficiență, sau un prag     capete, AC-uri (sau doar
 ferestre,                                        de temperatură afară       arată, în modul observă)
 senzori
```

Costul unui kWh de căldură se compară așa, cu o marjă de 5 % ca să nu comute încolo și încoace:

```
gaz = preț gaz per kWh / randament centrală
AC  = preț curent per kWh / COP(afară)
COP(afară) = COP la 7 °C + 0,08 × (afară − 7), minim 1,5
```

---

## Cerințe

- Home Assistant **2025.6** sau mai nou (orice tip de instalare: OS, Container, Core).
- Cel puțin un aparat de încălzire pe care Home Assistant îl poate comanda: termostatul centralei,
  capete termostatice (TRV) sau aere condiționate care pot încălzi. Un singur termostat ajunge ca să începi.
- *Opțional:* senzor de temperatură exterioară (sau o entitate de vreme), senzori de temperatură în
  camere, senzori de fereastră, un ajutor Program, prețurile la gaz și curent și o priză inteligentă
  cu măsurare pe centrală.
- Celsius sau Fahrenheit: HeatWise lucrează intern în °C și convertește la intrare și la ieșire cu
  conversia de unități a Home Assistant. Într-o casă setată pe °F setările se văd și se introduc în °F
  (nivelurile implicite devin 70 / 64 / 61 / 45 °F), citirile senzorilor, termostatelor și ale vremii
  sunt convertite din unitatea lor, iar țintele trimise termostatelor sunt în °F. Temperaturile din acest
  README sunt în °C. Orele de arzător pe grad-zi rămân în °C.

## Instalare

1. Apeși butonul **HACS** de mai sus ca să deschizi HeatWise în HACS (**Marketplace** din Home
   Assistant 2026.11+), îl instalezi și repornești Home Assistant. Sau îl adaugi de mână din
   **HACS → ⋮ → Custom repositories**, tip **Integration**:
   ```
   https://github.com/RazvanR1/HeatWise
   ```
   Fără HACS, copiezi `custom_components/heatwise` în `config/custom_components`.
2. Adaugi HeatWise cu acest buton sau din **Setări → Dispozitive și servicii → Adaugă integrare → HeatWise**:

   [![Deschide Home Assistant și începe configurarea HeatWise.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=heatwise)

3. Alegi ce ai: termostatul principal, senzorul de afară, persoanele, un program. Pe pagina următoare,
   centrala și clima din fișa tehnică. Poți lăsa orice gol.
4. Din meniul **Configurează** al integrării adaugi camere (capete, AC-uri), prețuri și priza centralei.
5. Deschizi **HeatWise** din bara laterală și pui [cardul HeatWise](#card-pentru-dashboard) pe orice dashboard.

**Treci de la automatizările tale?** Oprește **Control HeatWise**, urmărește panoul o zi-două, apoi
dezactivează automatizările vechi de încălzire și pornește **Control HeatWise**.

## Configurare (cele mai folositoare opțiuni)

| Opțiune | Implicit | Ce face |
|---|---|---|
| Termostatul principal | — | Termostatul centralei. Lasă gol pentru o casă încălzită doar cu AC. |
| Când HeatWise nu conduce | păstrează | Ce face termostatul principal când Home Assistant se oprește, când e oprit controlul sau când e șters HeatWise: păstrează ultima temperatură, o temperatură fixă sau un preset al termostatului (de ex. programul lui propriu, pus înapoi când revine HeatWise). La oprirea Home Assistant se aplică doar dacă pornești asta (un restart arată la fel). Când HeatWise preia din nou controlul, pune înapoi doar presetul pe care îl avea termostatul înainte sau *manual* dacă termostatul îl are; altfel lasă presetul cum e și îți trimite o notificare. |
| Persoane | — | Temperatura „plecat” când nu e nimeni acasă. Fără persoane, HeatWise consideră că e cineva acasă. |
| Cameră: persoanele camerei / distanța lor | — | Pe cameră, opțional. Cu persoane alese, „plecat”, plecarea lungă, eco când sunt aproape și încălzirea la venire urmează doar după ei (limitele și întârzierile sunt cele ale casei); motivul arată „Cei din camera asta sunt plecați”. Fără, camera urmează toată casa. |
| Program | — | Pornit = confort, oprit = eco. Fără el: confort cât e cineva acasă. |
| Senzor zi lucrătoare | — | Un senzor binar Workday (integrarea Workday, cu sărbătorile legale). Cu el, casa și fiecare cameră pot avea alt program în weekend și de sărbători. |
| Program în weekend și de sărbători | — | Folosit în zilele libere în locul programului de mai sus, pentru casă; fiecare cameră îl poate avea pe al ei. |
| Confort / Eco / Plecat / Îngheț | 21 / 18 / 16 / 7 °C | Nivelurile de temperatură. Camerele pot avea confort, eco și plecat proprii. |
| Oprește încălzirea peste | — | Temperatura de afară peste care se oprește încălzirea (histerezis 1 °C). |
| Plecat după | 10 min | Cât timp după plecarea ultimei persoane casa e considerată goală. |
| Plecare lungă după / temperatură | oprit / 14 °C | După atâtea ore fără nimeni acasă, casa coboară la această temperatură. Încălzirea când veniți spre casă merge în continuare. 0 ore: oprit. |
| Prognoza meteo | — | O entitate de vreme cu prognoză pe ore (de exemplu Met.no). Folosită la pornirea din timp, la alegerea centrală sau AC și la oprirea încălzirii înainte de zile calde. |
| Câte ore înainte în prognoză | 2 h | Câte ore următoare privesc alegerea centrală sau AC și oprirea din timp. 0: doar pornirea din timp folosește prognoza. |
| Păstrează modificările manuale | 120 min | Sau până la următorul pas din program. |
| Limba | Automat | Limba panoului, a textelor de decizie și a notificărilor; automat urmează Home Assistant. |
| Pornește din timp înainte de program | pornit | Pornește confortul înaintea programului după viteza de încălzire măsurată de HeatWise (1,5 °C/h până măsoară una). Are nevoie de un ajutor Program (Schedule). |
| Pornește cu cel mult atâtea minute înainte | 180 min | Limita de sus pentru pornirea din timp. |
| Oprește mai devreme înainte de finalul confortului | pornit | Trece pe eco înainte de finalul confortului când camera rămâne destul de caldă până la capăt, după cât de repede se răcește (învățat). |
| Oprește cu cel mult atâtea minute înainte / camera poate fi cu atât sub confort la final | 60 min / 0,5 °C | Limitele opririi mai devreme. |
| Distanța până acasă | — | Senzorii de distanță Proximity, câte unul pe persoană; dacă există, se folosește și senzorul de direcție din aceeași intrare. |
| Încălzește când e mai aproape de | 15 km | Cineva care vine spre casă (cu cel puțin 1 km mai aproape decât cel mai departe punct) în această distanță readuce casa la confort, cel mult 45 de minute. |
| Nimeni acasă, dar cineva mai aproape de | 0 km (oprit) | Cât nu e nimeni acasă și cineva e mai aproape de atât (din senzorii Proximity), casa rămâne pe eco în loc de plecat. |
| Spune-mi când e bine să aerisesc | pornit | Are nevoie de senzorul de umiditate de afară. O cameră peste 60 % și aer clar mai uscat afară: un mesaj, cel mult o dată la 6 ore, între 8:00 și 22:00, când e cineva acasă. |
| Protecție contra mucegaiului | pornit, 65 %, 2 h, 19 °C | Are nevoie de un senzor de umiditate pe cameră (sau pe casă). După atâta timp peste acea umiditate: mesaj să aerisești, iar camera stă cel puțin atât de caldă până scade umiditatea cu 3 %. |
| Trimite la | — | Serviciile de notificare pentru mesaje, de exemplu `notify.mobile_app_telefon`. |
| Alertele de fereastră se trimit și la | — | Servicii de notificare care primesc doar mesajele de fereastră deschisă, de exemplu telefonul altcuiva din casă. |
| Fereastră deschisă / dispozitiv care nu răspunde / raport săptămânal / raport lunar | pornit / pornit / pornit / pornit | Ce mesaje să trimită. Raportul săptămânal pleacă duminica la 19:00, cu eficiența încălzirii față de săptămâna trecută; cel lunar pe 1 ale lunii la 19:00, despre luna încheiată. |
| Amintește-mi să citesc contorul de gaz la fiecare | 14 zile | Un mesaj la 19:00 când n-a fost introdus niciun index de atâta timp. 0: oprit. |
| Sursa de căldură | Automat | Automat, doar centrala sau doar AC. |
| Folosește AC-ul peste | 8 °C | Pragul de temperatură exterioară când prețurile nu sunt cunoscute. |
| Nu folosi niciodată AC-ul sub | −15 °C | Sub această temperatură încălzește mereu centrala. |
| Temperatura de dimineață / începe / se termină | oprit / 05:00 / 09:00 | Între cele două ore confortul nu trece de temperatura asta. |
| Temperatura de noapte / începe / se termină | oprit / 00:00 / 06:00 | Între cele două ore eco coboară la temperatura asta. |
| Temperatura maximă pentru restul casei când o cameră cu valvă cere căldură | fără limită | Caloriferele fără valvă încălzesc ori de câte ori centrala merge pentru o cameră cu valvă. Cu o valoare, termostatul principal nu e ridicat niciodată peste ea: camera cu valvă poate rămâne puțin mai rece. |
| Restul casei cât încălzesc AC-urile | temperatura de plecat | Ce ține termostatul principal cât AC-urile încălzesc camerele lor. Niciodată peste ce cere programul casei. |
| Pornește / oprește AC-ul sub / peste țintă | 0,5 / 0,3 °C | Când pornește și oprește HeatWise un AC, după senzorul din cameră. 0 la oprire: fix la țintă. |
| Încălzește cu AC-ul o singură dată pe interval | oprit | După ce camera ajunge la țintă, AC-ul ei rămâne oprit până la următorul interval din program, chiar dacă se răcește. |
| Cu cât setează AC-ul peste țintă | 2 °C | Cât de sus setează HeatWise AC-ul ca să încălzească cu putere; reglajul se face după senzorul din cameră. |
| Preț gaz / curent | — | Un senzor sau o valoare fixă, per kWh. Gaz facturat în m³: 1 m³ ≈ 10,5 kWh. |
| Tipul centralei / puterea maximă la încălzire / randamentul (%) | nu știu / — / — | Din fișa tehnică. Randamentul e valoarea la sarcină maximă raportată la Hi (de exemplu 97,5 %); gol = media pentru tip (în condensare 0,93, clasică 0,84, nu știu 0,92, raportat la kWh de pe factura de gaz). Din putere pornește estimarea gazului pe oră de funcționare. |
| Capacitatea AC la încălzire / puterea consumată (W) | — | Din fișa tehnică (de exemplu 3399 W / 916 W → COP 3,71). Gol = din clasa energetică la încălzire (A+++ … B), altfel un COP mediu de 3,5. |
| Senzori de putere AC | — | Pe cameră: senzorii de putere (prizele) ai AC-urilor, pentru energia și costul cât încălzesc. |
| Sunt calorifere electrice / Senzori de putere ai caloriferelor / Puterea fiecărui calorifer | oprit / — / — | Pe cameră, când capetele ei sunt calorifere electrice (un `generic_thermostat` contează singur ca unul). Cu senzori de putere (prize) energia e măsurată; fără ei, fiecare calorifer numără puterea nominală cât termostatul lui spune că încălzește. La prețul curentului, cu tot cu tariful pe ore. |
| Capetele copiază termostatul principal | oprit | Pe cameră: capetele urmează termostatul centralei în loc de ținta proprie. |
| Corectează capetele după senzorul camerei / Deschide complet capetele o dată pe săptămână | pornit / pornit | Pe cameră. Ținta capului e mutată cu cât arată capul mai cald decât senzorul camerei; lunea la 10:00 capetele se deschid 5 minute ca să nu se blocheze (niciodată caloriferele electrice). |
| Baterie descărcată | pornit | Un mesaj când un cap, senzor sau termostat folosit de HeatWise are sub 20 %. |
| Senzor de putere centrală / Arzător pornit peste | — / 30 W | Arzător pornit și timpul de funcționare azi, din priza inteligentă. |
| Senzor de flacără / Modularea arzătorului / Senzor de apă caldă | — | În loc de priză: din OpenTherm, ems-esp, ebusd sau integrarea centralei. Flacăra dă timpul arzătorului, modularea (%) cântărește gazul, iar senzorul de apă caldă numără exact apa caldă. |
| Fără priză și fără senzor de flacără: folosește termostatul | oprit | Ultima variantă: timpul arzătorului e timpul în care termostatul arată că încălzește. Mai aproximativ, iar apa caldă nu se poate separa. |
| Indexul contorului de gaz | — | Un senzor cu indexul în m³ (integrarea furnizorului, numărător de impulsuri…). Fiecare citire nouă recalibrează m³ pe oră de funcționare. |
| Gaz pe oră de funcționare | din puterea centralei, altfel 1,5 m³/h | Valoarea de pornire până o învață din contor. |
| Socotește gazul după puterea prizei | pornit | O ardere la o putere mai mare decât de obicei contează proporțional mai mult (între 0,5× și 1,6×). Citirile contorului corectează scara. |
| Socotește separat apa caldă | pornit | Timpul în care arzătorul merge fără ca termostatul principal să ceară căldură (după 90 s de toleranță) e apă caldă. Are nevoie de termostatul principal. |
| Detectează ferestre deschise din scăderea temperaturii | pornit, 0,8 °C în 10 min, cel mult 30 min | Coboară camera la protecție la îngheț când senzorul ei scade brusc; revine imediat ce se încălzește din nou cu 0,3 °C. |
| Energie într-un m³ de gaz | 10,5 kWh | Puterea calorifică de pe factura de gaz. |

### Entități

| Entitate | Ce este |
|---|---|
| `climate.heatwise_<casa>` | Termostatul casei. Preseturi: program, confort, eco, plecat, boost (1 h). O temperatură setată e o modificare manuală. Oprit = protecție la îngheț. |
| `climate.heatwise_<camera>` | Câte unul pe cameră, aceleași comenzi. |
| `sensor.…_decision` | De ce face HeatWise ce face. Atributele arată și camerele care se încălzesc din timp, dacă vine cineva spre casă și modelul termic învățat pe fiecare cameră (`thermal_model`: puterea încălzirii, timpul mort, pierderea de căldură, corecția pornirii din timp și câte minute ia un grad acum). |
| `sensor.…_main_thermostat_target` | Ce cere HeatWise de la termostatul principal. |
| `sensor.…_heat_source` | `boiler` (centrala) sau `ac`, cu COP-ul estimat și costul unui kWh de căldură din fiecare (doar cu AC). |
| `sensor.…_burner_runtime_today` / `binary_sensor.…_burner_running` | Doar cu priză pe centrală. |
| `sensor.…_gas_today` / `…_gas_this_month` / `…_gas_this_year` / `…_gas_total` | Gazul consumat estimat, în m³ (totalul merge în panoul Energie). Doar cu priză pe centrală. |
| `sensor.…_gas_cost_today` / `…_this_month` / `…_this_year` | Costul gazului, dacă e setat prețul gazului. |
| `sensor.…_ac_heating_energy_today` / `…_this_month` / `…_this_year` și `…_ac_heating_cost_…` | Energia și costul AC-urilor cât încălzesc. Doar cu senzori de putere pe AC. |
| `sensor.…_electric_heater_energy_today` / `…_this_month` / `…_this_year` / `…_total` și `…_electric_heater_cost_…` | Energia și costul caloriferelor electrice. Doar cu senzori de putere sau puterea caloriferelor. |
| `sensor.…_hot_water_gas_today` / `…_this_month` / `…_this_year` și `…_hot_water_cost_…` | Gazul și costul apei calde (centrală mixtă cu termostat principal). |
| `sensor.…_heating_cost_today` / `…_this_month` / `…_this_year` | Gazul pentru încălzire și AC împreună; apa caldă e lăsată deoparte când e numărată separat. |
| `number.…_gas_meter_reading` | Scrii indexul contorului de gaz oricând îl citești; fiecare citire corectează estimarea. E și în panou. |
| `sensor.…_heating_efficiency` | Ore de arzător pentru încălzire pe grad-zi în săptămâna asta (sub 18 °C afară). Mai puțin e mai bine; compară săptămâni cu vreme diferită. Atribute: grade-zile și săptămâna trecută. Are nevoie de priză pe centrală și senzor de afară. |
| `button.…_send_weekly_report` | Trimite raportul săptămânal acum. |
| `button.…_send_monthly_report` | Trimite acum raportul lunii încheiate. |
| `sensor.…_gas_per_burner_hour` | Câți m³ pe oră de funcționare folosește acum și dacă i-a învățat din contor. |
| `binary_sensor.…_anyone_home` | Prezența așa cum o vede HeatWise (doar cu persoane). |
| `switch.…_heatwise_control` | Oprit = doar observă. |
| `switch.…_heat_with_air_conditioners` | Permite sau blochează încălzirea cu AC (doar cu AC). |

## Card pentru dashboard

HeatWise își aduce propriul card, încărcat de integrare pe orice dashboard (nimic de adăugat la
Resurse, nimic de instalat din HACS frontend). **Editează dashboard → Adaugă card → HeatWise**, sau în YAML:

```yaml
type: custom:heatwise-card
# house: <entry id>     # doar cu mai multe case HeatWise
show_presets: true      # Program / Confort / Eco / Plecat / Boost
show_rooms: true        # câte un rând pe cameră: temperatura → ținta
show_cost: true         # costul încălzirii azi și luna aceasta
```

Arată temperatura casei cu − și + pentru țintă, ce face HeatWise și de ce, modurile, fiecare cameră
și costul încălzirii. Apeși pe numele casei ca să deschizi panoul, pe o cameră sau pe temperatura mare
pentru detalii. Editorul vizual are aceleași comutatoare.

## Comenzi vocale (Assist)

HeatWise își adaugă propriile propoziții în asistentul vocal din Home Assistant, în toate cele nouă
limbi, fără nicio configurare. Le spui sau le scrii în Assist:

| Ce | Română | English |
|---|---|---|
| Schimbă modul (program, confort, eco, plecat, boost) | „pune casa pe eco”, „treci dormitorul pe confort”, „modul boost în living” | "set the house to eco", "switch the bedroom to comfort" |
| Costul încălzirii (azi, luna aceasta, anul acesta) | „cât a costat încălzirea luna asta”, „cât a costat încălzirea azi” | "how much did the heating cost this month" |
| Starea casei sau a unei camere | „cum merge încălzirea în dormitor”, „ce face heatwise” | "how is the heating in the bedroom" |

Fiecare propoziție are un cuvânt HeatWise (un mod, „încălzirea”, „HeatWise”), așa că propozițiile
Home Assistant, ca „pune 21 de grade în dormitor”, merg ca înainte. Numele camerelor se potrivesc
lejer („dormitorul” pentru „Dormitor”, cu sau fără diacritice).

Cu un agent AI de conversație (OpenAI, Anthropic, Google Generative AI, Ollama) cu controlul „Assist”
pornit, modelul primește aceleași trei comenzi ca unelte (`HeatWiseSetMode`, `HeatWiseHeatingCost`,
`HeatWiseStatus`), deci îl poți întreba cu vorbele tale.

## Confidențialitate

- Fără cloud, fără telemetrie. HeatWise doar citește și comandă entități din Home Assistant-ul tău.
- Starea lui (preseturi, modificări manuale, timpul arzătorului) e păstrată în `.storage` al Home Assistant.
- Panoul vorbește doar cu Home Assistant, prin API-ul websocket al Home Assistant.
- Fișierul de diagnostic nu conține numele casei, persoanele, destinatarii notificărilor, senzorii de
  sosire și cine vine acasă, ca să poată fi atașat la un issue public.

## Limitări actuale

- Limbi: română, engleză, germană, franceză, maghiară, italiană, spaniolă, poloneză și olandeză. Doar
  româna și engleza sunt scrise de un vorbitor nativ: corecturile la celelalte sunt binevenite. O limbă nouă
  înseamnă un fișier în `translations/`, un dicționar în `frontend/heatwise-panel.js` și unul în
  `frontend/heatwise-card.js`, propozițiile din `voice.py` și textele din `engine.py` (`REASONS`) și
  `smart.py` (`MESSAGES`, `MONTHS`) — PR-urile sunt binevenite. Nici propozițiile vocale în afară de română
  și engleză nu sunt verificate de vorbitori nativi.
- Consumul de gaz e o estimare din timpul și puterea arzătorului (±10 %) și se îmbunătățește cu fiecare
  citire a contorului. Pentru valori exacte, dă-i ca index un numărător de impulsuri de pe contor.
- Apa caldă folosită cât merge încălzirea se numără la încălzire: centrala nu-i poate spune lui HeatWise.
- Eficiența AC-ului (COP) e o estimare liniară simplă; pune *COP la 7 °C* din fișa tehnică a AC-ului
  pentru o comparație mai bună.
- O centrală cu termostat de cameră pornit/oprit poate fi rugată să încălzească doar prin acel
  termostat; camerele cu capete îi ridică ținta când au nevoie de căldură.

## Dezvoltare

```bash
pip install -r requirements_test.txt
pytest
```

Testele acoperă motorul de decizie (ținte, prezență, program, alegerea gaz/AC și histerezisul ei,
reglajul și „proprietatea” AC-urilor, cererea de căldură pentru centrală) și rulează integrarea
într-un Home Assistant real: configurare, opțiuni, modul doar observă, modificări manuale, prezență
API-ul panoului și propozițiile vocale (fiecare limbă, cap-coadă prin Assist).

Harta codului: `engine.py` (logica de decizie, fără Home Assistant) · `controller.py` (citește casa,
comandă aparatele) · `config_flow.py` (configurare și opțiuni) · `climate.py` / `sensor.py` /
`binary_sensor.py` / `switch.py` (entități) · `panel.py` + `frontend/heatwise-panel.js` (panoul din bara laterală) · `frontend/heatwise-card.js` (cardul
pentru dashboard) · `voice.py` (propoziții și intenții pentru Assist).

## Susține proiectul

HeatWise e gratuit și open source, făcut în timpul meu liber. Dacă îți ajută casa, îmi poți da o cafea ☕ sau poți trimite ceva prin Revolut – asta ține proiectul în viață.

<a href="https://buymeacoffee.com/razvanr1"><img src="https://img.buymeacoffee.com/button-api/?text=Buy%20me%20a%20coffee&emoji=%E2%98%95&slug=razvanr1&button_colour=FFDD00&font_colour=000000&font_family=Inter&outline_colour=000000&coffee_colour=ffffff" alt="Buy me a coffee" height="45"></a>
<a href="https://revolut.me/mirceah6ec"><img src="https://img.shields.io/badge/Revolut-191C1F?style=for-the-badge&logo=revolut&logoColor=white" alt="Revolut" height="45"></a>

## Licență

[MIT](LICENSE)
