/* HeatWise sidebar panel for Home Assistant. Plain web component, no build step. */

const STR = {
  en: {
    title: "HeatWise",
    controlling: "In control",
    observing: "Observing only",
    observing_hint: "HeatWise shows what it would do and sends no commands.",
    take_control: "Let HeatWise control",
    confirm_control: "Tap again: HeatWise will drive the boiler, valves and ACs",
    stop_control: "Observe only",
    source: "Heat source",
    boiler: "Boiler",
    ac: "Air conditioner",
    home: "Someone home",
    nobody: "Nobody home",
    target: "Target",
    now: "Now",
    outdoor: "Outdoor",
    boiler_target: "Main thermostat",
    burner_today: "Burner today",
    usage: "Consumption and cost",
    today: "Today",
    yesterday: "Yesterday",
    month: "This month",
    year: "This year",
    gas_row: "Gas",
    gas_heating: "Gas for heating",
    hot_water: "Hot water (gas)",
    meter: "Gas meter index",
    meter_save: "Save",
    meter_hint: "Read the meter and type the index: it corrects the gas estimate right away.",
    meter_saved: "Saved. The gas estimate is corrected from this reading.",
    meter_bad: "Type the index as a number, e.g. 312.456",
    ac_power: "AC electricity",
    heater_power: "Electric heaters",
    total: "Total heating",
    estimate_note: "Gas is estimated from the burner time and the plug power, and corrected at every meter reading. Hot water is counted apart from version 0.7. Counting starts when HeatWise is installed.",
    burning: "burning now",
    cop: "AC efficiency (COP)",
    cost: "Cost of 1 kWh of heat",
    gas: "gas",
    use_ac: "Heat with ACs",
    on: "On",
    off: "Off",
    heating: "Heating",
    idle: "Idle",
    stopped: "Off",
    manual_until: "Manual until",
    zones: "Rooms",
    chart: "Last 24 hours",
    room_temp: "House temperature",
    target_line: "HeatWise target",
    burner_on: "Burner on",
    no_house: "No HeatWise house yet. Add it from Settings → Devices & services → Add integration → HeatWise.",
    loading: "Loading…",
    no_history: "History appears after HeatWise has run for a while.",
    valve: "Valve",
    runs: "Runs",
    runs_hint: "Every run of the boiler and of the air conditioners. Pauses shorter than 10 minutes count as one run. Filter by period, device and purpose; the last row adds up what is shown. Sorted by time the runs are grouped by day (tap a day to open it); sorted by any other column all days are listed together. Tap a run with several starts to see each.",
    run_start: "From – to",
    run_time: "Burned",
    run_device: "Device",
    run_for: "For",
    run_use: "Use",
    run_cost: "Cost",
    run_heating: "Heating",
    run_hot_water: "Hot water",
    run_mixed: "Heating + hot water",
    run_cycles: "starts",
    run_details: "Tap for each start",
    run_all: "All",
    run_period: "Period",
    run_p_all: "Everything",
    run_p_7: "Last 7 days",
    run_p_30: "Last 30 days",
    run_total: "Total",
    run_none: "No runs for this filter.",
    run_more: "Show more",
    run_count: "runs",
    run_now: "running",
    no_runs: "Runs appear here from version 0.9.2.",
    on_the_way: "On the way home",
    nearby: "Someone nearby",
    workday: "Workday",
    day_off: "Weekend / holiday",
    preheat: "Warming up",
    optimal_stop: "Optimal stop",
    window: "Window open",
    mould: "Mould risk",
    air: "Good time to air",
    exercise: "Valve exercise",
    low_battery: "Low battery",
    batteries: "Batteries",
    humidity: "Humidity",
    dew_point: "dew point",
    mould_risk: "mould risk",
    people: { home: "Home", arriving: "On the way home", nearby: "Nearby", away: "Away", unknown: "Unknown" },
    presets: { schedule: "Schedule", comfort: "Comfort", eco: "Eco", away: "Away", boost: "Boost" },
  },
  ro: {
    title: "HeatWise",
    controlling: "Controlează",
    observing: "Doar observă",
    observing_hint: "HeatWise arată ce ar face și nu trimite nicio comandă.",
    take_control: "Lasă HeatWise să controleze",
    confirm_control: "Apasă din nou: HeatWise va comanda centrala, capetele și AC-urile",
    stop_control: "Doar observă",
    source: "Sursa de căldură",
    boiler: "Centrala",
    ac: "Aer condiționat",
    home: "E cineva acasă",
    nobody: "Nu e nimeni acasă",
    target: "Țintă",
    now: "Acum",
    outdoor: "Afară",
    boiler_target: "Termostatul principal",
    burner_today: "Arzător azi",
    usage: "Consum și cost",
    today: "Azi",
    yesterday: "Ieri",
    month: "Luna aceasta",
    year: "Anul acesta",
    gas_row: "Gaz",
    gas_heating: "Gaz pentru încălzire",
    hot_water: "Apă caldă (gaz)",
    meter: "Index contor gaz",
    meter_save: "Salvează",
    meter_hint: "Citește contorul și scrie indexul: corectează imediat estimarea gazului.",
    meter_saved: "Salvat. Estimarea gazului se corectează de la această citire.",
    meter_bad: "Scrie indexul ca număr, de ex. 312,456",
    ac_power: "Curent AC",
    heater_power: "Calorifere electrice",
    total: "Total încălzire",
    estimate_note: "Gazul e estimat din timpul și puterea arzătorului și corectat la fiecare citire a contorului. Apa caldă e numărată separat de la versiunea 0.7. Numărătoarea începe de la instalarea HeatWise.",
    burning: "arde acum",
    cop: "Eficiența AC (COP)",
    cost: "Cost 1 kWh căldură",
    gas: "gaz",
    use_ac: "Încălzire cu AC",
    on: "Pornit",
    off: "Oprit",
    heating: "Încălzește",
    idle: "În așteptare",
    stopped: "Oprit",
    manual_until: "Manual până la",
    zones: "Camere",
    chart: "Ultimele 24 de ore",
    room_temp: "Temperatura casei",
    target_line: "Ținta HeatWise",
    burner_on: "Arzător pornit",
    no_house: "Nu există încă o casă HeatWise. Adaug-o din Setări → Dispozitive și servicii → Adaugă integrare → HeatWise.",
    loading: "Se încarcă…",
    no_history: "Istoricul apare după ce HeatWise rulează o vreme.",
    valve: "Cap termostatic",
    runs: "Porniri",
    runs_hint: "Fiecare pornire a centralei și a climelor. Pauzele mai scurte de 10 minute se numără la aceeași pornire. Filtrează după perioadă, aparat și scop; ultimul rând adună ce e afișat. Sortate după oră, pornirile sunt grupate pe zile (atinge o zi ca s-o deschizi); sortate după orice altă coloană, apar toate zilele împreună. Atinge o pornire cu mai multe aprinderi ca să le vezi.",
    run_start: "De la – până la",
    run_time: "A ars",
    run_device: "Aparat",
    run_for: "Pentru",
    run_use: "Consum",
    run_cost: "Cost",
    run_heating: "Încălzire",
    run_hot_water: "Apă caldă",
    run_mixed: "Încălzire + apă caldă",
    run_cycles: "porniri",
    run_details: "Atinge pentru fiecare pornire",
    run_all: "Toate",
    run_period: "Perioada",
    run_p_all: "Tot",
    run_p_7: "Ultimele 7 zile",
    run_p_30: "Ultimele 30 de zile",
    run_total: "Total",
    run_none: "Nicio pornire pentru filtrul ales.",
    run_more: "Arată mai multe",
    run_count: "porniri",
    run_now: "merge acum",
    no_runs: "Pornirile apar aici de la versiunea 0.9.2.",
    on_the_way: "Vine cineva acasă",
    nearby: "Cineva e aproape",
    workday: "Zi lucrătoare",
    day_off: "Weekend / sărbătoare",
    preheat: "Preîncălzire",
    optimal_stop: "Oprire optimă",
    window: "Fereastră deschisă",
    mould: "Risc de mucegai",
    air: "Bun de aerisit",
    exercise: "Mișcare capete",
    low_battery: "Baterie descărcată",
    batteries: "Baterii",
    humidity: "Umiditate",
    dew_point: "punct de rouă",
    mould_risk: "risc de mucegai",
    people: { home: "Acasă", arriving: "Vine spre casă", nearby: "Aproape", away: "Plecat", unknown: "Necunoscut" },
    presets: { schedule: "Program", comfort: "Confort", eco: "Eco", away: "Plecat", boost: "Boost" },
  },
  de: {
    title: "HeatWise",
    controlling: "Steuert",
    observing: "Nur beobachten",
    observing_hint: "HeatWise zeigt, was es tun würde, und sendet keine Befehle.",
    take_control: "HeatWise steuern lassen",
    confirm_control: "Nochmal tippen: HeatWise steuert Heizkessel, Ventile und Klimaanlagen",
    stop_control: "Nur beobachten",
    source: "Wärmequelle",
    boiler: "Heizkessel",
    ac: "Klimaanlage",
    home: "Jemand zu Hause",
    nobody: "Niemand zu Hause",
    target: "Ziel",
    now: "Jetzt",
    outdoor: "Außen",
    boiler_target: "Hauptthermostat",
    burner_today: "Brenner heute",
    usage: "Verbrauch und Kosten",
    today: "Heute",
    yesterday: "Gestern",
    month: "Dieser Monat",
    year: "Dieses Jahr",
    gas_row: "Gas",
    gas_heating: "Gas zum Heizen",
    hot_water: "Warmwasser (Gas)",
    meter: "Gaszählerstand",
    meter_save: "Speichern",
    meter_hint: "Lies den Zähler ab und gib den Stand ein: er korrigiert die Gasschätzung sofort.",
    meter_saved: "Gespeichert. Die Gasschätzung wird mit diesem Stand korrigiert.",
    meter_bad: "Gib den Stand als Zahl ein, z. B. 312,456",
    ac_power: "Strom Klimaanlage",
    heater_power: "Elektroheizungen",
    total: "Heizung gesamt",
    estimate_note: "Gas wird aus der Brennerzeit und der Steckdosenleistung geschätzt und bei jedem Zählerstand korrigiert. Warmwasser wird ab Version 0.7 getrennt gezählt. Die Zählung beginnt mit der Installation von HeatWise.",
    burning: "brennt gerade",
    cop: "Effizienz der Klimaanlage (COP)",
    cost: "Kosten von 1 kWh Wärme",
    gas: "Gas",
    use_ac: "Mit Klimaanlagen heizen",
    on: "An",
    off: "Aus",
    heating: "Heizt",
    idle: "Ruht",
    stopped: "Aus",
    manual_until: "Manuell bis",
    zones: "Räume",
    chart: "Letzte 24 Stunden",
    room_temp: "Haustemperatur",
    target_line: "HeatWise-Ziel",
    burner_on: "Brenner an",
    no_house: "Noch kein HeatWise-Haus. Füge es hinzu unter Einstellungen → Geräte & Dienste → Integration hinzufügen → HeatWise.",
    loading: "Lädt…",
    no_history: "Der Verlauf erscheint, nachdem HeatWise eine Weile gelaufen ist.",
    valve: "Ventil",
    runs: "Läufe",
    runs_hint: "Jeder Lauf des Heizkessels und der Klimaanlagen. Pausen unter 10 Minuten zählen als ein Lauf. Filtere nach Zeitraum, Gerät und Zweck; die letzte Zeile summiert das Angezeigte. Nach Zeit sortiert sind die Läufe nach Tagen gruppiert (tippe auf einen Tag, um ihn zu öffnen); nach einer anderen Spalte sortiert werden alle Tage zusammen gelistet. Tippe auf einen Lauf mit mehreren Starts, um jeden zu sehen.",
    run_start: "Von – bis",
    run_time: "Gebrannt",
    run_device: "Gerät",
    run_for: "Für",
    run_use: "Verbrauch",
    run_cost: "Kosten",
    run_heating: "Heizung",
    run_hot_water: "Warmwasser",
    run_mixed: "Heizung + Warmwasser",
    run_cycles: "Starts",
    run_details: "Tippen für jeden Start",
    run_all: "Alle",
    run_period: "Zeitraum",
    run_p_all: "Alles",
    run_p_7: "Letzte 7 Tage",
    run_p_30: "Letzte 30 Tage",
    run_total: "Gesamt",
    run_none: "Keine Läufe für diesen Filter.",
    run_more: "Mehr anzeigen",
    run_count: "Läufe",
    run_now: "läuft",
    no_runs: "Läufe erscheinen hier ab Version 0.9.2.",
    on_the_way: "Auf dem Heimweg",
    nearby: "Jemand in der Nähe",
    workday: "Arbeitstag",
    day_off: "Wochenende / Feiertag",
    preheat: "Vorheizen",
    optimal_stop: "Optimaler Stopp",
    window: "Fenster offen",
    mould: "Schimmelgefahr",
    air: "Gute Zeit zum Lüften",
    exercise: "Ventilbewegung",
    low_battery: "Batterie schwach",
    batteries: "Batterien",
    humidity: "Feuchtigkeit",
    dew_point: "Taupunkt",
    mould_risk: "Schimmelgefahr",
    people: { home: "Zu Hause", arriving: "Auf dem Heimweg", nearby: "In der Nähe", away: "Unterwegs", unknown: "Unbekannt" },
    presets: { schedule: "Zeitplan", comfort: "Komfort", eco: "Eco", away: "Abwesend", boost: "Boost" },
  },
  fr: {
    title: "HeatWise",
    controlling: "Pilote",
    observing: "Observe seulement",
    observing_hint: "HeatWise montre ce qu'il ferait et n'envoie aucune commande.",
    take_control: "Laisser HeatWise piloter",
    confirm_control: "Touchez encore : HeatWise pilotera la chaudière, les vannes et les climatiseurs",
    stop_control: "Observer seulement",
    source: "Source de chaleur",
    boiler: "Chaudière",
    ac: "Climatiseur",
    home: "Quelqu'un à la maison",
    nobody: "Personne à la maison",
    target: "Cible",
    now: "Maintenant",
    outdoor: "Extérieur",
    boiler_target: "Thermostat principal",
    burner_today: "Brûleur aujourd'hui",
    usage: "Consommation et coût",
    today: "Aujourd'hui",
    yesterday: "Hier",
    month: "Ce mois-ci",
    year: "Cette année",
    gas_row: "Gaz",
    gas_heating: "Gaz pour le chauffage",
    hot_water: "Eau chaude (gaz)",
    meter: "Index du compteur de gaz",
    meter_save: "Enregistrer",
    meter_hint: "Relevez le compteur et saisissez l'index : il corrige l'estimation du gaz immédiatement.",
    meter_saved: "Enregistré. L'estimation du gaz est corrigée à partir de ce relevé.",
    meter_bad: "Saisissez l'index comme un nombre, par ex. 312,456",
    ac_power: "Électricité clim",
    heater_power: "Radiateurs électriques",
    total: "Chauffage total",
    estimate_note: "Le gaz est estimé à partir du temps de brûleur et de la puissance de la prise, et corrigé à chaque relevé du compteur. L'eau chaude est comptée à part depuis la version 0.7. Le comptage commence à l'installation de HeatWise.",
    burning: "allumé",
    cop: "Efficacité du climatiseur (COP)",
    cost: "Coût d'1 kWh de chaleur",
    gas: "gaz",
    use_ac: "Chauffer avec les clims",
    on: "Allumé",
    off: "Éteint",
    heating: "Chauffe",
    idle: "Au repos",
    stopped: "Éteint",
    manual_until: "Manuel jusqu'à",
    zones: "Pièces",
    chart: "Dernières 24 heures",
    room_temp: "Température de la maison",
    target_line: "Cible HeatWise",
    burner_on: "Brûleur allumé",
    no_house: "Pas encore de maison HeatWise. Ajoutez-la via Paramètres → Appareils et services → Ajouter une intégration → HeatWise.",
    loading: "Chargement…",
    no_history: "L'historique apparaît après que HeatWise a fonctionné un moment.",
    valve: "Vanne",
    runs: "Cycles",
    runs_hint: "Chaque cycle de la chaudière et des climatiseurs. Les pauses de moins de 10 minutes comptent comme un seul cycle. Filtrez par période, appareil et usage ; la dernière ligne additionne ce qui est affiché. Triés par heure, les cycles sont groupés par jour (touchez un jour pour l'ouvrir) ; triés par une autre colonne, tous les jours sont listés ensemble. Touchez un cycle à plusieurs démarrages pour voir chacun.",
    run_start: "De – à",
    run_time: "Brûlé",
    run_device: "Appareil",
    run_for: "Pour",
    run_use: "Consommation",
    run_cost: "Coût",
    run_heating: "Chauffage",
    run_hot_water: "Eau chaude",
    run_mixed: "Chauffage + eau chaude",
    run_cycles: "démarrages",
    run_details: "Touchez pour chaque démarrage",
    run_all: "Tous",
    run_period: "Période",
    run_p_all: "Tout",
    run_p_7: "7 derniers jours",
    run_p_30: "30 derniers jours",
    run_total: "Total",
    run_none: "Aucun cycle pour ce filtre.",
    run_more: "Afficher plus",
    run_count: "cycles",
    run_now: "en cours",
    no_runs: "Les cycles apparaissent ici à partir de la version 0.9.2.",
    on_the_way: "Rentre à la maison",
    nearby: "Quelqu'un tout près",
    workday: "Jour ouvré",
    day_off: "Week-end / jour férié",
    preheat: "Préchauffage",
    optimal_stop: "Arrêt optimal",
    window: "Fenêtre ouverte",
    mould: "Risque de moisissure",
    air: "Bon moment pour aérer",
    exercise: "Dégommage des vannes",
    low_battery: "Pile faible",
    batteries: "Piles",
    humidity: "Humidité",
    dew_point: "point de rosée",
    mould_risk: "risque de moisissure",
    people: { home: "À la maison", arriving: "Rentre", nearby: "Tout près", away: "Absent", unknown: "Inconnu" },
    presets: { schedule: "Planning", comfort: "Confort", eco: "Éco", away: "Absence", boost: "Boost" },
  },
  hu: {
    title: "HeatWise",
    controlling: "Irányít",
    observing: "Csak figyel",
    observing_hint: "A HeatWise megmutatja, mit tenne, és nem küld parancsot.",
    take_control: "Irányítson a HeatWise",
    confirm_control: "Koppints újra: a HeatWise vezérli a kazánt, a szelepeket és a klímákat",
    stop_control: "Csak figyeljen",
    source: "Hőforrás",
    boiler: "Kazán",
    ac: "Klíma",
    home: "Valaki otthon",
    nobody: "Senki sincs otthon",
    target: "Cél",
    now: "Most",
    outdoor: "Kint",
    boiler_target: "Fő termosztát",
    burner_today: "Égő ma",
    usage: "Fogyasztás és költség",
    today: "Ma",
    yesterday: "Tegnap",
    month: "Ebben a hónapban",
    year: "Ebben az évben",
    gas_row: "Gáz",
    gas_heating: "Gáz fűtésre",
    hot_water: "Melegvíz (gáz)",
    meter: "Gázóra állása",
    meter_save: "Mentés",
    meter_hint: "Olvasd le a gázórát és írd be az állást: azonnal korrigálja a gázbecslést.",
    meter_saved: "Mentve. A gázbecslés ebből a leolvasásból korrigálva.",
    meter_bad: "Az állást számként írd be, pl. 312,456",
    ac_power: "Klíma áram",
    heater_power: "Elektromos fűtőtestek",
    total: "Fűtés összesen",
    estimate_note: "A gázt az égőidőből és a dugalj teljesítményéből becsüli, és minden gázóra-leolvasáskor korrigálja. A melegvizet a 0.7-es verziótól külön számolja. A számolás a HeatWise telepítésétől indul.",
    burning: "most ég",
    cop: "Klíma hatékonysága (COP)",
    cost: "1 kWh hő ára",
    gas: "gáz",
    use_ac: "Fűtés klímákkal",
    on: "Be",
    off: "Ki",
    heating: "Fűt",
    idle: "Pihen",
    stopped: "Ki",
    manual_until: "Kézi eddig:",
    zones: "Szobák",
    chart: "Utolsó 24 óra",
    room_temp: "Ház hőmérséklete",
    target_line: "HeatWise cél",
    burner_on: "Égő be",
    no_house: "Még nincs HeatWise ház. Add hozzá: Beállítások → Eszközök és szolgáltatások → Integráció hozzáadása → HeatWise.",
    loading: "Betöltés…",
    no_history: "Az előzmények azután jelennek meg, hogy a HeatWise egy ideig fut.",
    valve: "Szelep",
    runs: "Működések",
    runs_hint: "A kazán és a klímák minden működése. A 10 percnél rövidebb szünetek egy működésnek számítanak. Szűrj időszakra, eszközre és célra; az utolsó sor összeadja a látottakat. Idő szerint rendezve a működések naponként csoportosulnak (koppints egy napra a megnyitáshoz); más oszlop szerint rendezve minden nap együtt látszik. Koppints egy több indításos működésre, hogy mindet lásd.",
    run_start: "Ettől – eddig",
    run_time: "Égett",
    run_device: "Eszköz",
    run_for: "Mire",
    run_use: "Fogyasztás",
    run_cost: "Költség",
    run_heating: "Fűtés",
    run_hot_water: "Melegvíz",
    run_mixed: "Fűtés + melegvíz",
    run_cycles: "indítás",
    run_details: "Koppints az indításokért",
    run_all: "Mind",
    run_period: "Időszak",
    run_p_all: "Minden",
    run_p_7: "Utolsó 7 nap",
    run_p_30: "Utolsó 30 nap",
    run_total: "Összesen",
    run_none: "Nincs működés ehhez a szűrőhöz.",
    run_more: "Több",
    run_count: "működés",
    run_now: "fut",
    no_runs: "A működések a 0.9.2-es verziótól jelennek meg itt.",
    on_the_way: "Hazafelé tart",
    nearby: "Valaki a közelben",
    workday: "Munkanap",
    day_off: "Hétvége / ünnep",
    preheat: "Előfűtés",
    optimal_stop: "Optimális leállás",
    window: "Nyitott ablak",
    mould: "Penészveszély",
    air: "Jó idő szellőztetni",
    exercise: "Szelepmozgatás",
    low_battery: "Gyenge elem",
    batteries: "Elemek",
    humidity: "Páratartalom",
    dew_point: "harmatpont",
    mould_risk: "penészveszély",
    people: { home: "Otthon", arriving: "Hazafelé tart", nearby: "A közelben", away: "Távol", unknown: "Ismeretlen" },
    presets: { schedule: "Ütemezés", comfort: "Komfort", eco: "Eco", away: "Távol", boost: "Boost" },
  },
  it: {
    title: "HeatWise",
    controlling: "Comanda",
    observing: "Solo osservazione",
    observing_hint: "HeatWise mostra cosa farebbe e non invia comandi.",
    take_control: "Lascia comandare HeatWise",
    confirm_control: "Tocca di nuovo: HeatWise comanderà caldaia, valvole e condizionatori",
    stop_control: "Solo osservare",
    source: "Fonte di calore",
    boiler: "Caldaia",
    ac: "Condizionatore",
    home: "Qualcuno in casa",
    nobody: "Nessuno in casa",
    target: "Obiettivo",
    now: "Ora",
    outdoor: "Esterno",
    boiler_target: "Termostato principale",
    burner_today: "Bruciatore oggi",
    usage: "Consumi e costi",
    today: "Oggi",
    yesterday: "Ieri",
    month: "Questo mese",
    year: "Quest'anno",
    gas_row: "Gas",
    gas_heating: "Gas per il riscaldamento",
    hot_water: "Acqua calda (gas)",
    meter: "Lettura contatore gas",
    meter_save: "Salva",
    meter_hint: "Leggi il contatore e scrivi la lettura: corregge subito la stima del gas.",
    meter_saved: "Salvato. La stima del gas è corretta da questa lettura.",
    meter_bad: "Scrivi la lettura come numero, ad es. 312,456",
    ac_power: "Elettricità clima",
    heater_power: "Radiatori elettrici",
    total: "Riscaldamento totale",
    estimate_note: "Il gas è stimato dal tempo di bruciatore e dalla potenza della presa, e corretto a ogni lettura del contatore. L'acqua calda è contata a parte dalla versione 0.7. Il conteggio parte dall'installazione di HeatWise.",
    burning: "acceso ora",
    cop: "Efficienza del condizionatore (COP)",
    cost: "Costo di 1 kWh di calore",
    gas: "gas",
    use_ac: "Scalda con i clima",
    on: "Acceso",
    off: "Spento",
    heating: "Scalda",
    idle: "Inattivo",
    stopped: "Spento",
    manual_until: "Manuale fino alle",
    zones: "Stanze",
    chart: "Ultime 24 ore",
    room_temp: "Temperatura della casa",
    target_line: "Obiettivo HeatWise",
    burner_on: "Bruciatore acceso",
    no_house: "Ancora nessuna casa HeatWise. Aggiungila da Impostazioni → Dispositivi e servizi → Aggiungi integrazione → HeatWise.",
    loading: "Caricamento…",
    no_history: "Lo storico compare dopo che HeatWise ha funzionato per un po'.",
    valve: "Valvola",
    runs: "Funzionamenti",
    runs_hint: "Ogni funzionamento della caldaia e dei condizionatori. Le pause sotto i 10 minuti contano come un solo funzionamento. Filtra per periodo, dispositivo e uso; l'ultima riga somma quanto mostrato. Ordinati per ora sono raggruppati per giorno (tocca un giorno per aprirlo); ordinati per un'altra colonna tutti i giorni sono elencati insieme. Tocca un funzionamento con più avvii per vederli tutti.",
    run_start: "Da – a",
    run_time: "Bruciato",
    run_device: "Dispositivo",
    run_for: "Per",
    run_use: "Consumo",
    run_cost: "Costo",
    run_heating: "Riscaldamento",
    run_hot_water: "Acqua calda",
    run_mixed: "Riscaldamento + acqua calda",
    run_cycles: "avvii",
    run_details: "Tocca per ogni avvio",
    run_all: "Tutti",
    run_period: "Periodo",
    run_p_all: "Tutto",
    run_p_7: "Ultimi 7 giorni",
    run_p_30: "Ultimi 30 giorni",
    run_total: "Totale",
    run_none: "Nessun funzionamento per questo filtro.",
    run_more: "Mostra altro",
    run_count: "funzionamenti",
    run_now: "in corso",
    no_runs: "I funzionamenti compaiono qui dalla versione 0.9.2.",
    on_the_way: "Sta tornando a casa",
    nearby: "Qualcuno vicino",
    workday: "Giorno lavorativo",
    day_off: "Fine settimana / festivo",
    preheat: "Preriscaldamento",
    optimal_stop: "Arresto ottimale",
    window: "Finestra aperta",
    mould: "Rischio muffa",
    air: "Momento giusto per arieggiare",
    exercise: "Movimento valvole",
    low_battery: "Batteria scarica",
    batteries: "Batterie",
    humidity: "Umidità",
    dew_point: "punto di rugiada",
    mould_risk: "rischio muffa",
    people: { home: "A casa", arriving: "Sta tornando", nearby: "Vicino", away: "Fuori", unknown: "Sconosciuto" },
    presets: { schedule: "Programma", comfort: "Comfort", eco: "Eco", away: "Assenza", boost: "Boost" },
  },
  es: {
    title: "HeatWise",
    controlling: "Controla",
    observing: "Solo observa",
    observing_hint: "HeatWise muestra lo que haría y no envía ninguna orden.",
    take_control: "Dejar que HeatWise controle",
    confirm_control: "Toca otra vez: HeatWise controlará la caldera, las válvulas y los aires",
    stop_control: "Solo observar",
    source: "Fuente de calor",
    boiler: "Caldera",
    ac: "Aire acondicionado",
    home: "Alguien en casa",
    nobody: "Nadie en casa",
    target: "Objetivo",
    now: "Ahora",
    outdoor: "Exterior",
    boiler_target: "Termostato principal",
    burner_today: "Quemador hoy",
    usage: "Consumo y coste",
    today: "Hoy",
    yesterday: "Ayer",
    month: "Este mes",
    year: "Este año",
    gas_row: "Gas",
    gas_heating: "Gas para calefacción",
    hot_water: "Agua caliente (gas)",
    meter: "Lectura del contador de gas",
    meter_save: "Guardar",
    meter_hint: "Lee el contador y escribe la lectura: corrige la estimación de gas al momento.",
    meter_saved: "Guardado. La estimación de gas se corrige con esta lectura.",
    meter_bad: "Escribe la lectura como número, p. ej. 312,456",
    ac_power: "Electricidad del aire",
    heater_power: "Radiadores eléctricos",
    total: "Calefacción total",
    estimate_note: "El gas se estima a partir del tiempo de quemador y la potencia del enchufe, y se corrige con cada lectura del contador. El agua caliente se cuenta aparte desde la versión 0.7. El recuento empieza al instalar HeatWise.",
    burning: "encendido ahora",
    cop: "Eficiencia del aire (COP)",
    cost: "Coste de 1 kWh de calor",
    gas: "gas",
    use_ac: "Calentar con aires",
    on: "Encendido",
    off: "Apagado",
    heating: "Calentando",
    idle: "En reposo",
    stopped: "Apagado",
    manual_until: "Manual hasta",
    zones: "Habitaciones",
    chart: "Últimas 24 horas",
    room_temp: "Temperatura de la casa",
    target_line: "Objetivo de HeatWise",
    burner_on: "Quemador encendido",
    no_house: "Aún no hay ninguna casa HeatWise. Añádela en Ajustes → Dispositivos y servicios → Añadir integración → HeatWise.",
    loading: "Cargando…",
    no_history: "El historial aparece cuando HeatWise lleva un rato funcionando.",
    valve: "Válvula",
    runs: "Ciclos",
    runs_hint: "Cada ciclo de la caldera y de los aires acondicionados. Las pausas de menos de 10 minutos cuentan como un solo ciclo. Filtra por periodo, dispositivo y uso; la última fila suma lo mostrado. Ordenados por hora, los ciclos se agrupan por día (toca un día para abrirlo); ordenados por otra columna, todos los días se listan juntos. Toca un ciclo con varios arranques para ver cada uno.",
    run_start: "De – a",
    run_time: "Quemado",
    run_device: "Dispositivo",
    run_for: "Para",
    run_use: "Consumo",
    run_cost: "Coste",
    run_heating: "Calefacción",
    run_hot_water: "Agua caliente",
    run_mixed: "Calefacción + agua caliente",
    run_cycles: "arranques",
    run_details: "Toca para ver cada arranque",
    run_all: "Todos",
    run_period: "Periodo",
    run_p_all: "Todo",
    run_p_7: "Últimos 7 días",
    run_p_30: "Últimos 30 días",
    run_total: "Total",
    run_none: "No hay ciclos para este filtro.",
    run_more: "Mostrar más",
    run_count: "ciclos",
    run_now: "en marcha",
    no_runs: "Los ciclos aparecen aquí desde la versión 0.9.2.",
    on_the_way: "Volviendo a casa",
    nearby: "Alguien cerca",
    workday: "Día laborable",
    day_off: "Fin de semana / festivo",
    preheat: "Precalentando",
    optimal_stop: "Parada óptima",
    window: "Ventana abierta",
    mould: "Riesgo de moho",
    air: "Buen momento para ventilar",
    exercise: "Ejercicio de válvulas",
    low_battery: "Batería baja",
    batteries: "Baterías",
    humidity: "Humedad",
    dew_point: "punto de rocío",
    mould_risk: "riesgo de moho",
    people: { home: "En casa", arriving: "Volviendo a casa", nearby: "Cerca", away: "Fuera", unknown: "Desconocido" },
    presets: { schedule: "Horario", comfort: "Confort", eco: "Eco", away: "Ausente", boost: "Boost" },
  },
  pl: {
    title: "HeatWise",
    controlling: "Steruje",
    observing: "Tylko obserwuje",
    observing_hint: "HeatWise pokazuje, co by zrobił, i nie wysyła żadnych poleceń.",
    take_control: "Pozwól HeatWise sterować",
    confirm_control: "Dotknij jeszcze raz: HeatWise będzie sterować kotłem, zaworami i klimatyzatorami",
    stop_control: "Tylko obserwuj",
    source: "Źródło ciepła",
    boiler: "Kocioł",
    ac: "Klimatyzator",
    home: "Ktoś w domu",
    nobody: "Nikogo w domu",
    target: "Cel",
    now: "Teraz",
    outdoor: "Na zewnątrz",
    boiler_target: "Główny termostat",
    burner_today: "Palnik dziś",
    usage: "Zużycie i koszt",
    today: "Dziś",
    yesterday: "Wczoraj",
    month: "Ten miesiąc",
    year: "Ten rok",
    gas_row: "Gaz",
    gas_heating: "Gaz na ogrzewanie",
    hot_water: "Ciepła woda (gaz)",
    meter: "Stan licznika gazu",
    meter_save: "Zapisz",
    meter_hint: "Odczytaj licznik i wpisz stan: od razu koryguje szacunek gazu.",
    meter_saved: "Zapisano. Szacunek gazu jest korygowany według tego odczytu.",
    meter_bad: "Wpisz stan jako liczbę, np. 312,456",
    ac_power: "Prąd klimatyzatorów",
    heater_power: "Grzejniki elektryczne",
    total: "Ogrzewanie łącznie",
    estimate_note: "Gaz jest szacowany z czasu pracy palnika i mocy gniazdka oraz korygowany przy każdym odczycie licznika. Ciepła woda jest liczona osobno od wersji 0.7. Liczenie zaczyna się od instalacji HeatWise.",
    burning: "pali się teraz",
    cop: "Sprawność klimatyzatora (COP)",
    cost: "Koszt 1 kWh ciepła",
    gas: "gaz",
    use_ac: "Grzej klimatyzatorami",
    on: "Wł.",
    off: "Wył.",
    heating: "Grzeje",
    idle: "Bezczynny",
    stopped: "Wył.",
    manual_until: "Ręcznie do",
    zones: "Pokoje",
    chart: "Ostatnie 24 godziny",
    room_temp: "Temperatura domu",
    target_line: "Cel HeatWise",
    burner_on: "Palnik włączony",
    no_house: "Nie ma jeszcze domu HeatWise. Dodaj go w Ustawienia → Urządzenia i usługi → Dodaj integrację → HeatWise.",
    loading: "Ładowanie…",
    no_history: "Historia pojawi się, gdy HeatWise popracuje przez chwilę.",
    valve: "Zawór",
    runs: "Cykle",
    runs_hint: "Każdy cykl pracy kotła i klimatyzatorów. Przerwy krótsze niż 10 minut liczą się jako jeden cykl. Filtruj według okresu, urządzenia i celu; ostatni wiersz sumuje to, co widać. Posortowane według czasu cykle są grupowane po dniach (dotknij dnia, by go otworzyć); posortowane według innej kolumny wszystkie dni są pokazane razem. Dotknij cyklu z kilkoma startami, by zobaczyć każdy.",
    run_start: "Od – do",
    run_time: "Palił się",
    run_device: "Urządzenie",
    run_for: "Dla",
    run_use: "Zużycie",
    run_cost: "Koszt",
    run_heating: "Ogrzewanie",
    run_hot_water: "Ciepła woda",
    run_mixed: "Ogrzewanie + ciepła woda",
    run_cycles: "startów",
    run_details: "Dotknij, by zobaczyć starty",
    run_all: "Wszystkie",
    run_period: "Okres",
    run_p_all: "Wszystko",
    run_p_7: "Ostatnie 7 dni",
    run_p_30: "Ostatnie 30 dni",
    run_total: "Razem",
    run_none: "Brak cykli dla tego filtra.",
    run_more: "Pokaż więcej",
    run_count: "cykli",
    run_now: "pracuje",
    no_runs: "Cykle pojawiają się tu od wersji 0.9.2.",
    on_the_way: "W drodze do domu",
    nearby: "Ktoś w pobliżu",
    workday: "Dzień roboczy",
    day_off: "Weekend / święto",
    preheat: "Nagrzewanie",
    optimal_stop: "Optymalne zatrzymanie",
    window: "Otwarte okno",
    mould: "Ryzyko pleśni",
    air: "Dobry moment na wietrzenie",
    exercise: "Ruszanie zaworów",
    low_battery: "Słaba bateria",
    batteries: "Baterie",
    humidity: "Wilgotność",
    dew_point: "punkt rosy",
    mould_risk: "ryzyko pleśni",
    people: { home: "W domu", arriving: "Wraca do domu", nearby: "W pobliżu", away: "Poza domem", unknown: "Nieznane" },
    presets: { schedule: "Harmonogram", comfort: "Komfort", eco: "Eko", away: "Poza domem", boost: "Boost" },
  },
  nl: {
    title: "HeatWise",
    controlling: "Regelt",
    observing: "Alleen observeren",
    observing_hint: "HeatWise laat zien wat het zou doen en stuurt geen opdrachten.",
    take_control: "HeatWise laten regelen",
    confirm_control: "Tik nog eens: HeatWise gaat de ketel, kranen en airco's aansturen",
    stop_control: "Alleen observeren",
    source: "Warmtebron",
    boiler: "Ketel",
    ac: "Airco",
    home: "Iemand thuis",
    nobody: "Niemand thuis",
    target: "Doel",
    now: "Nu",
    outdoor: "Buiten",
    boiler_target: "Hoofdthermostaat",
    burner_today: "Brander vandaag",
    usage: "Verbruik en kosten",
    today: "Vandaag",
    yesterday: "Gisteren",
    month: "Deze maand",
    year: "Dit jaar",
    gas_row: "Gas",
    gas_heating: "Gas voor verwarming",
    hot_water: "Warm water (gas)",
    meter: "Gasmeterstand",
    meter_save: "Opslaan",
    meter_hint: "Lees de meter af en typ de stand: het corrigeert de gasschatting meteen.",
    meter_saved: "Opgeslagen. De gasschatting wordt met deze stand gecorrigeerd.",
    meter_bad: "Typ de stand als getal, bijv. 312,456",
    ac_power: "Stroom airco",
    heater_power: "Elektrische kachels",
    total: "Verwarming totaal",
    estimate_note: "Gas wordt geschat uit de branderttijd en het vermogen van de stekker, en bij elke meterstand gecorrigeerd. Warm water wordt vanaf versie 0.7 apart geteld. Het tellen begint bij de installatie van HeatWise.",
    burning: "brandt nu",
    cop: "Efficiëntie van de airco (COP)",
    cost: "Kosten van 1 kWh warmte",
    gas: "gas",
    use_ac: "Verwarmen met airco's",
    on: "Aan",
    off: "Uit",
    heating: "Verwarmt",
    idle: "Rust",
    stopped: "Uit",
    manual_until: "Handmatig tot",
    zones: "Kamers",
    chart: "Laatste 24 uur",
    room_temp: "Huistemperatuur",
    target_line: "HeatWise-doel",
    burner_on: "Brander aan",
    no_house: "Nog geen HeatWise-huis. Voeg het toe via Instellingen → Apparaten en diensten → Integratie toevoegen → HeatWise.",
    loading: "Laden…",
    no_history: "De geschiedenis verschijnt als HeatWise een tijdje heeft gedraaid.",
    valve: "Kraan",
    runs: "Branduren",
    runs_hint: "Elke run van de ketel en de airco's. Pauzes korter dan 10 minuten tellen als één run. Filter op periode, apparaat en doel; de laatste rij telt het getoonde op. Gesorteerd op tijd zijn de runs per dag gegroepeerd (tik op een dag om hem te openen); gesorteerd op een andere kolom staan alle dagen samen. Tik op een run met meerdere starts om ze allemaal te zien.",
    run_start: "Van – tot",
    run_time: "Gebrand",
    run_device: "Apparaat",
    run_for: "Voor",
    run_use: "Verbruik",
    run_cost: "Kosten",
    run_heating: "Verwarming",
    run_hot_water: "Warm water",
    run_mixed: "Verwarming + warm water",
    run_cycles: "starts",
    run_details: "Tik voor elke start",
    run_all: "Alle",
    run_period: "Periode",
    run_p_all: "Alles",
    run_p_7: "Laatste 7 dagen",
    run_p_30: "Laatste 30 dagen",
    run_total: "Totaal",
    run_none: "Geen runs voor dit filter.",
    run_more: "Meer tonen",
    run_count: "runs",
    run_now: "loopt",
    no_runs: "Runs verschijnen hier vanaf versie 0.9.2.",
    on_the_way: "Onderweg naar huis",
    nearby: "Iemand dichtbij",
    workday: "Werkdag",
    day_off: "Weekend / feestdag",
    preheat: "Voorverwarmen",
    optimal_stop: "Optimale stop",
    window: "Raam open",
    mould: "Schimmelrisico",
    air: "Goed moment om te luchten",
    exercise: "Kranen bewegen",
    low_battery: "Batterij bijna leeg",
    batteries: "Batterijen",
    humidity: "Vochtigheid",
    dew_point: "dauwpunt",
    mould_risk: "schimmelrisico",
    people: { home: "Thuis", arriving: "Onderweg naar huis", nearby: "Dichtbij", away: "Weg", unknown: "Onbekend" },
    presets: { schedule: "Schema", comfort: "Comfort", eco: "Eco", away: "Afwezig", boost: "Boost" },
  },
};

const ICONS = { house: "mdi:home-thermometer", ac: "mdi:air-conditioner", trv: "mdi:radiator", mixed: "mdi:radiator" };
const PRESETS = ["schedule", "comfort", "eco", "away", "boost"];
const PRESET_ICONS = {
  schedule: "mdi:calendar-clock", comfort: "mdi:sofa-outline", eco: "mdi:leaf", away: "mdi:account-arrow-right-outline", boost: "mdi:rocket-launch-outline",
};
// icon and colour of a room's reason line
const REASON_ICONS = {
  coast: ["mdi:timer-sand-complete", "cool"],
  preheat: ["mdi:sun-thermometer-outline", "heat"],
  arriving: ["mdi:car-arrow-left", "heat"],
  nearby: ["mdi:map-marker-radius-outline", ""],
  away: ["mdi:home-export-outline", ""],
  long_away: ["mdi:airplane", ""],
  people_arriving: ["mdi:car-arrow-left", "heat"],
  people_nearby: ["mdi:map-marker-radius-outline", ""],
  people_away: ["mdi:account-arrow-right-outline", ""],
  people_long_away: ["mdi:airplane", ""],
  window_open: ["mdi:window-open-variant", "warn"],
  window_drop: ["mdi:window-open-variant", "warn"],
  mould: ["mdi:water-percent-alert", "warn"],
  warm_outside: ["mdi:white-balance-sunny", ""],
  warm_soon: ["mdi:weather-partly-cloudy", ""],
  manual: ["mdi:hand-back-right-outline", "warn"],
  schedule_comfort: ["mdi:calendar-check-outline", ""],
  schedule_eco: ["mdi:calendar-clock", ""],
  night: ["mdi:weather-night", ""],
  morning: ["mdi:weather-sunset-up", ""],
  off: ["mdi:snowflake-alert", ""],
};

const esc = (v) =>
  String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

const num = (v) => {
  const n = parseFloat(v);
  return Number.isFinite(n) ? n : null;
};

const fmtT = (v, digits = 1) => (v === null || v === undefined ? "–" : `${Number(v).toFixed(digits)}°`);

class HeatWisePanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._houses = null;
    this._idx = 0;
    this._history = null;
    this._confirm = null;
    this._pending = {};
    this._sig = "";
    this._raf = null;
    this.shadowRoot.addEventListener("click", (ev) => this._onClick(ev));
    this.shadowRoot.addEventListener("change", (ev) => {
      const el = ev.target.closest("select[data-act]");
      if (!el) return;
      const map = { "run-period": "_runPeriod", "run-device": "_runDevice", "run-kind": "_runKind" };
      if (map[el.dataset.act]) {
        this[map[el.dataset.act]] = el.value;
        this._runLimit = 30;
        this._schedule(true);
      }
    });
    this.shadowRoot.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" && ev.target?.id === "meter") this._saveMeter(ev.target.dataset.entity);
    });
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) this._load();
    else this._watchPeople();
    this._schedule();
  }

  /* People's status comes from HeatWise: ask again soon after anyone's location changes. */
  _watchPeople() {
    const ids = new Set();
    for (const h of this._houses || []) for (const z of h.zones || []) for (const p of z.people || []) ids.add(p.entity);
    if (!ids.size) return;
    const sig = [...ids].map((id) => this._st(id)?.state).join("|");
    if (this._peopleSig !== undefined && sig !== this._peopleSig && !this._peopleTimer) {
      this._peopleTimer = setTimeout(() => { this._peopleTimer = null; this._load(); }, 3000);
    }
    this._peopleSig = sig;
  }

  set narrow(v) {
    this._narrow = v;
    this._schedule(true);
  }

  set panel(_p) {}

  connectedCallback() {
    this._timer = setInterval(() => this._load(), 60000);
    this._htimer = setInterval(() => this._loadHistory(), 300000);
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    clearInterval(this._htimer);
  }

  get _t() {
    const lang = (this._house?.language || this._hass?.language || "en").slice(0, 2);
    return STR[lang] || STR.en;
  }

  get _house() {
    return this._houses?.[this._idx] || null;
  }

  _st(id) {
    return id ? this._hass?.states?.[id] : undefined;
  }

  async _load() {
    if (!this._hass) return;
    try {
      const res = await this._hass.callWS({ type: "heatwise/status" });
      this._houses = res.houses || [];
      if (this._idx >= this._houses.length) this._idx = 0;
      this._error = null;
    } catch (err) {
      this._error = err?.message || String(err);
    }
    this._schedule(true);
    if (!this._history) this._loadHistory();
  }

  async _loadHistory() {
    const h = this._house;
    if (!h || !this._hass) return;
    const house = h.zones.find((z) => z.kind === "house");
    const ids = [house?.climate, h.entities.boiler_target, h.outdoor, h.entities.burner_running].filter(Boolean);
    try {
      const start = new Date(Date.now() - 24 * 3600 * 1000).toISOString();
      const res = await this._hass.callWS({
        type: "history/history_during_period",
        start_time: start,
        entity_ids: ids,
        minimal_response: false,
        no_attributes: false,
        significant_changes_only: false,
      });
      this._history = { res, ids: { house: house?.climate, target: h.entities.boiler_target, outdoor: h.outdoor, burner: h.entities.burner_running } };
    } catch (_e) {
      this._history = { res: {}, ids: {} };
    }
    this._schedule(true);
  }

  _schedule(force = false) {
    if (force) this._sig = "";
    if (this._raf) return;
    this._raf = requestAnimationFrame(() => {
      this._raf = null;
      this._render();
    });
  }

  _signature() {
    const h = this._house;
    if (!h) return `none-${this._error}-${!!this._houses}`;
    const ids = [...h.zones.map((z) => z.climate), ...Object.values(h.entities), h.outdoor, ...(h.batteries || []).map((b) => b.entity)];
    return ids.map((id) => this._st(id)?.last_updated || "").join("|") + `|${this._confirm}|${this._narrow}|${this._idx}`;
  }

  /* ------------------------------------------------------------ actions */
  _call(domain, service, data) {
    return this._hass.callService(domain, service, data);
  }

  _onClick(ev) {
    const el = ev.target.closest("[data-act]");
    if (!el) return;
    const { act, entity, value } = el.dataset;
    if (act === "preset") this._call("climate", "set_preset_mode", { entity_id: entity, preset_mode: value });
    else if (act === "fold") {
      this._folded = this._folded || {};
      const was = this._folded[value] ?? value === "runs";
      this._folded[value] = !was;
      this._schedule(true);
    } else if (act === "temp") this._nudge(entity, parseFloat(value));
    else if (act === "power") this._call("climate", "set_hvac_mode", { entity_id: entity, hvac_mode: value });
    else if (act === "house") {
      this._idx = parseInt(value, 10);
      this._history = null;
      this._loadHistory();
      this._schedule(true);
    } else if (act === "run-open") {
      this._openRuns = this._openRuns || new Set();
      if (this._openRuns.has(value)) this._openRuns.delete(value);
      else this._openRuns.add(value);
      this._schedule(true);
    } else if (act === "run-sort") {
      const cur = this._runSort || { key: "start", dir: -1 };
      this._runSort = cur.key === value ? { key: value, dir: -cur.dir } : { key: value, dir: -1 };
      this._runLimit = 30;
      this._schedule(true);
    } else if (act === "run-more") {
      this._runLimit = (this._runLimit || 30) + 30;
      this._schedule(true);
    } else if (act === "run-day") {
      this._openDays = this._openDays || new Set();
      if (this._openDays.has(value)) this._openDays.delete(value);
      else this._openDays.add(value);
      this._schedule(true);
    } else if (act === "run-device") {
      this._runDevice = value;
      this._schedule(true);
    } else if (act === "control") this._toggleControl(entity, value === "on");
    else if (act === "use_ac") this._call("switch", value === "on" ? "turn_on" : "turn_off", { entity_id: entity });
    else if (act === "meter") this._saveMeter(entity);
  }

  async _saveMeter(entity) {
    const input = this.shadowRoot.querySelector("#meter");
    if (!input || !entity) return;
    const value = parseFloat(String(input.value).trim().replace(/\s/g, "").replace(",", "."));
    if (!Number.isFinite(value) || value < 0) {
      this._meterMsg = { ok: false, text: this._t.meter_bad };
      this._schedule(true);
      return;
    }
    try {
      await this._call("number", "set_value", { entity_id: entity, value });
      input.value = "";
      this._meterMsg = { ok: true, text: this._t.meter_saved };
    } catch (err) {
      this._meterMsg = { ok: false, text: err?.message || String(err) };
    }
    this._schedule(true);
  }

  _toggleControl(entity, turnOn) {
    if (!turnOn) {
      this._call("switch", "turn_off", { entity_id: entity });
      return;
    }
    if (this._confirm !== "control") {
      this._confirm = "control";
      clearTimeout(this._confirmTimer);
      this._confirmTimer = setTimeout(() => {
        this._confirm = null;
        this._schedule(true);
      }, 5000);
      this._schedule(true);
      return;
    }
    this._confirm = null;
    this._call("switch", "turn_on", { entity_id: entity });
    this._schedule(true);
  }

  _nudge(entity, direction) {
    // Everything in the unit Home Assistant shows (°C or °F): the climate entity
    // gives its own limits and step, already converted.
    const a = this._st(entity)?.attributes || {};
    const min = num(a.min_temp) ?? (this._fahrenheit ? 41 : 5);
    const max = num(a.max_temp) ?? (this._fahrenheit ? 86 : 30);
    const step = num(a.target_temp_step) || (this._fahrenheit ? 1 : 0.5);
    const base =
      this._pending[entity]?.value ?? num(a.temperature) ?? num(a.current_temperature) ?? (min + max) / 2;
    const raw = Math.round((base + Math.sign(direction) * step) / step) * step;
    const value = Math.min(max, Math.max(min, Number(raw.toFixed(2))));
    clearTimeout(this._pending[entity]?.timer);
    const timer = setTimeout(() => {
      delete this._pending[entity];
      this._call("climate", "set_temperature", { entity_id: entity, temperature: value });
    }, 700);
    this._pending[entity] = { value, timer };
    this._schedule(true);
  }

  /* ------------------------------------------------------------- render */
  _render() {
    if (!this._hass) return;
    const sig = this._signature();
    if (sig === this._sig) return;
    this._sig = sig;
    const t = this._t;
    let body;
    if (this._error) body = `<div class="empty">${esc(this._error)}</div>`;
    else if (!this._houses) body = `<div class="empty">${t.loading}</div>`;
    else if (!this._houses.length) body = `<div class="empty">${esc(t.no_house)}</div>`;
    else body = this._renderHouse(this._house);

    // keep what is being typed in the meter field across re-renders
    const typing = this.shadowRoot.querySelector("#meter");
    const kept = typing ? { v: typing.value, f: this.shadowRoot.activeElement === typing } : null;

    this.shadowRoot.innerHTML = `<style>${CSS}</style>
      <div class="toolbar">
        <ha-menu-button></ha-menu-button>
        <div class="title"><ha-icon icon="mdi:radiator"></ha-icon>${t.title}</div>
        ${this._houses && this._houses.length > 1 ? `<div class="tabs">${this._houses
          .map((h, i) => `<button class="tab ${i === this._idx ? "active" : ""}" data-act="house" data-value="${i}">${esc(h.name)}</button>`)
          .join("")}</div>` : ""}
      </div>
      <div class="content">${body}</div>`;
    const menu = this.shadowRoot.querySelector("ha-menu-button");
    if (menu) {
      menu.hass = this._hass;
      menu.narrow = this._narrow;
    }
    const meter = this.shadowRoot.querySelector("#meter");
    if (meter && kept) {
      meter.value = kept.v;
      if (kept.f) meter.focus();
    }
  }

  _renderHouse(h) {
    const t = this._t;
    const e = h.entities;
    const control = this._st(e.control);
    const controlling = control?.state === "on";
    const decision = this._st(e.decision);
    const da = decision?.attributes || {};
    const source = this._st(e.heat_source);
    const home = this._st(e.anyone_home);
    const house = h.zones.find((z) => z.kind === "house");
    const rooms = h.zones.filter((z) => z.kind !== "house");

    const pill = (cls, icon, text, title = "") =>
      `<span class="pill ${cls}" ${title ? `title="${esc(title)}"` : ""}><ha-icon icon="${icon}"></ha-icon>${esc(text)}</span>`;
    const pills = [
      controlling ? pill("ok", "mdi:robot-outline", t.controlling) : pill("warn", "mdi:eye-outline", t.observing, t.observing_hint),
    ];
    if (source && h.has_ac) {
      const isAc = source.state === "ac";
      pills.push(pill(isAc ? "ac" : "heat", isAc ? "mdi:air-conditioner" : "mdi:fire", isAc ? t.ac : t.boiler));
    }
    if (da.on_the_way_home) pills.push(pill("ac", "mdi:car-arrow-left", t.on_the_way));
    else if (home && home.state === "on") pills.push(pill("", "mdi:home-account", t.home));
    else if (da.nearby) pills.push(pill("", "mdi:map-marker-radius-outline", t.nearby));
    else if (home && home.state === "off") pills.push(pill("", "mdi:home-export-outline", t.nobody));
    if (da.day_off === true) pills.push(pill("", "mdi:calendar-star", t.day_off));
    else if (da.day_off === false) pills.push(pill("", "mdi:calendar-blank-outline", t.workday));

    const controlBtn = e.control
      ? controlling
        ? `<button class="btn ghost" data-act="control" data-entity="${e.control}" data-value="off">${t.stop_control}</button>`
        : `<button class="btn ${this._confirm === "control" ? "danger" : "primary"}" data-act="control" data-entity="${e.control}" data-value="on">${this._confirm === "control" ? t.confirm_control : t.take_control}</button>`
      : "";

    return `
      <div class="status">
        <div class="pills">${pills.join("")}</div>
        <div class="status-actions">
          ${e.use_ac ? this._switch(e.use_ac, t.use_ac, "use_ac") : ""}
          ${controlBtn}
        </div>
      </div>
      ${house ? this._renderHero(h, house, decision, source) : ""}
      ${rooms.length ? `<div class="grid">${rooms.map((z) => this._renderZone(z, da)).join("")}</div>` : ""}
      ${this._section("chart", t.chart, `<div class="card chart-card">${this._renderChart()}</div>`)}
      ${this._renderUsage(h)}
      ${this._renderRuns(h)}
      ${this._renderHumidity(h)}
      ${this._renderBatteries(h)}`;
  }

  /* A section whose title folds it away; runs start folded (long table). */
  _section(key, title, body, extra = "") {
    const folded = this._folded?.[key] ?? key === "runs";
    return `<button class="sec ${folded ? "folded" : ""}" data-act="fold" data-value="${key}">
        <ha-icon icon="mdi:chevron-down"></ha-icon><span>${esc(title)}</span>${extra ? `<span class="sec-extra">${extra}</span>` : ""}</button>
      ${folded ? "" : body}`;
  }

  _switch(entity, label, act) {
    const st = this._st(entity);
    const on = st?.state === "on";
    return `<button class="toggle ${on ? "on" : ""}" data-act="${act}" data-entity="${entity}" data-value="${on ? "off" : "on"}">
      <span class="knob"></span>${esc(label)}</button>`;
  }

  get _fahrenheit() {
    return this._hass?.config?.unit_system?.temperature === "°F";
  }

  _targetOf(zone) {
    const st = this._st(zone.climate);
    return this._pending[zone.climate]?.value ?? num(st?.attributes?.temperature);
  }

  _presetRow(zone) {
    const st = this._st(zone.climate);
    const cur = st?.attributes?.preset_mode;
    return `<div class="seg">${PRESETS.map(
      (p) => `<button class="${cur === p ? "active" : ""}" data-act="preset" data-entity="${zone.climate}" data-value="${p}" title="${this._t.presets[p]}"><ha-icon icon="${PRESET_ICONS[p]}"></ha-icon><span>${this._t.presets[p]}</span></button>`
    ).join("")}</div>`;
  }

  _actionBadge(st) {
    const t = this._t;
    if (!st || st.state === "off") return `<span class="badge off">${t.stopped}</span>`;
    if (st.attributes.hvac_action === "heating") return `<span class="badge heating"><ha-icon icon="mdi:fire"></ha-icon>${t.heating}</span>`;
    return `<span class="badge">${t.idle}</span>`;
  }

  _manual(st) {
    const until = st?.attributes?.manual_until;
    if (!until) return "";
    const d = new Date(until);
    const time = d.toLocaleTimeString(this._hass.language || undefined, { hour: "2-digit", minute: "2-digit" });
    return `<span class="tag warn"><ha-icon icon="mdi:hand-back-right-outline"></ha-icon>${this._t.manual_until} ${time}</span>`;
  }

  _tempControl(zone) {
    const target = this._targetOf(zone);
    return `<div class="stepper">
      <button data-act="temp" data-entity="${zone.climate}" data-value="-1" aria-label="-"><ha-icon icon="mdi:minus"></ha-icon></button>
      <div class="target"><span class="label">${this._t.target}</span><span class="val">${fmtT(target)}</span></div>
      <button data-act="temp" data-entity="${zone.climate}" data-value="1" aria-label="+"><ha-icon icon="mdi:plus"></ha-icon></button>
    </div>`;
  }

  _powerBtn(zone, st) {
    const on = st && st.state !== "off";
    return `<button class="icon-btn ${on ? "on" : ""}" data-act="power" data-entity="${zone.climate}" data-value="${on ? "off" : "heat"}" title="${on ? this._t.on : this._t.off}">
      <ha-icon icon="mdi:power"></ha-icon></button>`;
  }

  /* What the smart features are doing right now, as small tags. */
  _insights(h, da) {
    const t = this._t;
    const tag = (cls, icon, label, list) => {
      const names = Array.isArray(list) ? list.filter(Boolean) : [];
      return `<span class="tag ${cls}"><ha-icon icon="${icon}"></ha-icon>${esc(label)}${names.length ? `<b>${esc(names.join(", "))}</b>` : ""}</span>`;
    };
    const out = [];
    if (da.preheating?.length) out.push(tag("heat", "mdi:sun-thermometer-outline", t.preheat, da.preheating));
    if (da.stopped_early?.length) out.push(tag("cool", "mdi:timer-sand-complete", t.optimal_stop, da.stopped_early));
    if (da.window_suspected?.length) out.push(tag("warn", "mdi:window-open-variant", t.window, da.window_suspected));
    if (da.mould_risk?.length) out.push(tag("warn", "mdi:water-percent-alert", t.mould, da.mould_risk));
    if (da.good_time_to_air?.length) out.push(tag("ok", "mdi:weather-windy", t.air, da.good_time_to_air));
    if (da.valve_exercise) out.push(tag("", "mdi:rotate-right", t.exercise));
    if (da.low_battery?.length) {
      const names = da.low_battery.map((id) => (h.batteries || []).find((b) => b.entity === id)?.name || this._st(id)?.attributes?.friendly_name || id);
      out.push(tag("bad", "mdi:battery-alert-variant-outline", t.low_battery, names));
    }
    return out.join("");
  }

  _renderHero(h, zone, decision, source) {
    const st = this._st(zone.climate);
    const cur = num(st?.attributes?.current_temperature);
    const text = decision?.state && decision.state !== "unknown" ? decision.state : st?.attributes?.explanation || "";
    const heating = st?.attributes?.hvac_action === "heating";
    const tags = this._manual(st) + this._insights(h, decision?.attributes || {});
    return `<div class="card hero ${heating ? "heating" : ""}">
      <div class="hero-top">
        <div class="hero-main">
          <div class="head"><ha-icon icon="${ICONS.house}"></ha-icon><span class="name">${esc(zone.name)}</span>${this._actionBadge(st)}${this._powerBtn(zone, st)}</div>
          <div class="hero-temp">${fmtT(cur)}</div>
          <div class="decision">${esc(text)}</div>
        </div>
        <div class="hero-side">
          ${this._tempControl(zone)}
          ${this._presetRow(zone)}
        </div>
      </div>
      ${tags ? `<div class="tags">${tags}</div>` : ""}
      ${this._people(zone)}
      ${this._renderStats(h, source)}
    </div>`;
  }

  _renderStats(h, source) {
    const t = this._t;
    const tiles = [];
    const out = this._st(h.outdoor);
    if (out) {
      const v = h.outdoor.startsWith("weather.") ? num(out.attributes.temperature) : num(out.state);
      tiles.push(this._tile("mdi:thermometer", t.outdoor, fmtT(v)));
    }
    const bt = this._st(h.entities.boiler_target);
    if (bt) tiles.push(this._tile("mdi:thermostat", t.boiler_target, fmtT(num(bt.state))));
    const rt = this._st(h.entities.burner_runtime);
    if (rt) {
      const hours = num(rt.state) || 0;
      const hh = Math.floor(hours);
      const mm = Math.round((hours - hh) * 60);
      const burning = this._st(h.entities.burner_running)?.state === "on";
      tiles.push(this._tile("mdi:fire", t.burner_today, `${hh} h ${String(mm).padStart(2, "0")} min`, burning ? `<span class="live"></span>` : ""));
    }
    if (source) {
      const a = source.attributes;
      if (a.estimated_cop) tiles.push(this._tile("mdi:air-conditioner", t.cop, Number(a.estimated_cop).toFixed(1)));
      if (a.gas_cost_per_kwh_heat && a.ac_cost_per_kwh_heat) {
        tiles.push(this._tile("mdi:cash", t.cost, `${Number(a.ac_cost_per_kwh_heat).toFixed(2)} AC · ${Number(a.gas_cost_per_kwh_heat).toFixed(2)} ${t.gas}`));
      }
    }
    return tiles.length ? `<div class="stats">${tiles.join("")}</div>` : "";
  }

  _renderUsage(h) {
    const t = this._t;
    const p = h.periods || {};
    const val = (kind, period) => {
      const st = this._st(p[kind]?.[period]);
      if (!st || st.state === "unavailable" || st.state === "unknown") return null;
      return { v: num(st.state), unit: st.attributes.unit_of_measurement || "" };
    };
    const cell = (amount, cost) => {
      if (!amount && !cost) return `<td class="muted">–</td>`;
      const a = amount && amount.v !== null ? `${amount.v.toFixed(amount.unit === "m³" ? 2 : 1)} ${esc(amount.unit)}` : "";
      const c = cost && cost.v !== null ? `${cost.v.toFixed(2)} ${esc(cost.unit)}` : "";
      return `<td><div class="amt">${c || a}</div>${c && a ? `<div class="sub">${a}</div>` : ""}</td>`;
    };
    const periods = ["today", "month", "year"];
    const rows = [];
    const split = h.hot_water_split && p.hot_water?.today && this._st(p.hot_water.today);
    const minus = (a, b) => (a && a.v !== null ? { v: Math.max(0, a.v - (b?.v || 0)), unit: a.unit } : a);
    if (p.gas?.today && this._st(p.gas.today)) {
      if (split) {
        rows.push(`<tr><th><ha-icon icon="mdi:radiator"></ha-icon>${t.gas_heating}</th>${periods
          .map((x) => cell(minus(val("gas", x), val("hot_water", x)), minus(val("gas_cost", x), val("hot_water_cost", x))))
          .join("")}</tr>`);
      } else {
        rows.push(`<tr><th><ha-icon icon="mdi:meter-gas"></ha-icon>${t.gas_row}</th>${periods.map((x) => cell(val("gas", x), val("gas_cost", x))).join("")}</tr>`);
      }
    }
    if (p.ac_energy?.today && this._st(p.ac_energy.today)) {
      rows.push(`<tr><th><ha-icon icon="mdi:air-conditioner"></ha-icon>${t.ac_power}</th>${periods.map((x) => cell(val("ac_energy", x), val("ac_cost", x))).join("")}</tr>`);
    }
    if (p.heater_energy?.today && this._st(p.heater_energy.today)) {
      rows.push(`<tr><th><ha-icon icon="mdi:lightning-bolt"></ha-icon>${t.heater_power}</th>${periods.map((x) => cell(val("heater_energy", x), val("heater_cost", x))).join("")}</tr>`);
    }
    if (!rows.length) return "";
    if (p.heating_cost?.today && this._st(p.heating_cost.today)) {
      rows.push(`<tr class="total"><th><ha-icon icon="mdi:cash"></ha-icon>${t.total}</th>${periods.map((x) => cell(null, val("heating_cost", x))).join("")}</tr>`);
    }
    if (split) {
      rows.push(`<tr class="extra"><th><ha-icon icon="mdi:water-boiler"></ha-icon>${t.hot_water}</th>${periods.map((x) => cell(val("hot_water", x), val("hot_water_cost", x))).join("")}</tr>`);
    }
    return this._section("usage", t.usage, `
      <div class="card usage"><table>
        <thead><tr><th></th>${periods.map((x) => `<th>${t[x]}</th>`).join("")}</tr></thead>
        <tbody>${rows.join("")}</tbody></table>
        <div class="note">${t.estimate_note}</div>
        ${this._renderMeter(h)}</div>`);
  }

  _renderRuns(h) {
    const t = this._t;
    const all = h.runs || [];
    const lang = (h.language && h.language !== "auto" ? h.language : this._hass?.language || "en").slice(0, 2);
    if (!all.length) return this._section("runs", t.runs, `<div class="card"><div class="note">${t.no_runs}</div></div>`);
    const sort = this._runSort || { key: "start", dir: -1 };
    const filter = this._runDevice || "all";
    const openDays = this._openDays || new Set();
    const hm = (iso) => new Date(iso).toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" });
    const fmtDur = (s) => {
      const m = Math.round(s / 60);
      return m >= 60 ? `${Math.floor(m / 60)} h ${m % 60} min` : `${Math.max(m, 1)} min`;
    };
    const devLabel = (r) => (r.is_ac ? `${t.ac} ${r.device_name}` : t.boiler);
    const kindLabel = (r) => (r.is_ac ? t.run_heating : { heating: t.run_heating, hot_water: t.run_hot_water, mixed: t.run_mixed }[r.kind]);
    const money = (v) => `${Number(v).toFixed(2)} ${esc(h.currency || "")}`;
    // device filter
    const devices = [...new Map(all.map((r) => [r.device, devLabel(r)])).entries()];
    const period = this._runPeriod || "all";
    const kindF = this._runKind || "all";
    const startOfDay = (offset) => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() - offset); return d.getTime(); };
    const from = { today: startOfDay(0), yesterday: startOfDay(1), d7: startOfDay(6), d30: startOfDay(29), all: 0 }[period] ?? 0;
    const to = period === "yesterday" ? startOfDay(0) : Infinity;
    const runs = all.filter((r) => {
      const ms = new Date(r.start).getTime();
      if (ms < from || ms >= to) return false;
      if (filter !== "all" && r.device !== filter) return false;
      if (kindF !== "all" && (r.is_ac ? "heating" : r.kind) !== kindF) return false;
      return true;
    });
    // sort inside each day
    const val = {
      start: (r) => new Date(r.start).getTime(),
      on_s: (r) => r.on_s,
      device: (r) => devLabel(r),
      kind: (r) => kindLabel(r),
      amount: (r) => r.amount,
      cost: (r) => r.cost ?? -1,
    }[sort.key] || ((r) => new Date(r.start).getTime());
    const cmp = (a, b) => {
      const x = val(a), y = val(b);
      return (typeof x === "string" ? x.localeCompare(y) : x - y) * sort.dir;
    };
    // group by day
    const dayKey = (iso) => {
      const d = new Date(iso);
      return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    };
    const today = dayKey(new Date().toISOString());
    const yday = dayKey(new Date(Date.now() - 86400000).toISOString());
    const groups = new Map();
    for (const r of runs) {
      const k = dayKey(r.start);
      if (!groups.has(k)) groups.set(k, []);
      groups.get(k).push(r);
    }
    const now = Date.now();
    const flat = sort.key !== "start";
    const dayShort = (iso) => {
      const k = dayKey(iso);
      if (k === today) return "";
      if (k === yday) return `${t.yesterday} `;
      return `${new Date(iso).toLocaleDateString(lang, { day: "numeric", month: "short" })} `;
    };
    const row = (r) => {
      const live = now - new Date(r.end).getTime() < 120000;
      const segs = r.segments || [[r.start, r.end]];
      const key = `${r.device}|${r.start}`;
      const open = this._openRuns?.has(key);
      const why = r.kind === "hot_water" ? "" : [r.reason_text, ...(r.is_ac ? [] : r.zones || [])].filter(Boolean).map(esc).join(" · ");
      const use = `${Number(r.amount).toFixed(r.unit === "m³" ? 3 : 2)} ${r.unit}`;
      const cost = r.cost === null || r.cost === undefined ? "–" : money(r.cost);
      const cycles = segs.length > 1 ? `<div class="sub">${segs.length} ${t.run_cycles}</div>` : "";
      const detail = segs.length > 1 && open
        ? `<tr class="segs"><td colspan="6">${segs.map((x) => `<span>${hm(x[0])} – ${hm(x[1])} (${fmtDur((new Date(x[1]) - new Date(x[0])) / 1000)})</span>`).join("")}</td></tr>`
        : "";
      const icon = r.is_ac ? "mdi:air-conditioner" : r.kind === "hot_water" ? "mdi:water-boiler" : "mdi:fire";
      return `<tr class="${segs.length > 1 ? "clickable" : ""}" ${segs.length > 1 ? `data-act="run-open" data-value="${esc(key)}" title="${t.run_details}"` : ""}>
        <td>${flat ? dayShort(r.start) : ""}${hm(r.start)} – ${live ? "…" : hm(r.end)}${live ? `<div class="sub live">${t.run_now}</div>` : ""}</td>
        <td>${fmtDur(r.on_s)}${cycles}</td>
        <td><ha-icon icon="${icon}"></ha-icon> ${esc(devLabel(r))}</td>
        <td>${kindLabel(r)}${why ? `<div class="sub">${why}</div>` : ""}</td>
        <td>${use}</td>
        <td><div class="amt">${cost}</div></td></tr>${detail}`;
    };
    const keys = [...groups.keys()].sort().reverse();
    if (sort.dir === 1) keys.reverse();
    const limit = this._runLimit || 30;
    const sortedAll = flat ? runs.slice().sort(cmp) : [];
    const body = flat ? sortedAll.slice(0, limit).map(row) : keys.map((k) => {
      const list = groups.get(k).slice().sort(cmp);
      const isToday = k === today;
      const open = isToday ? !openDays.has(`-${k}`) : openDays.has(k);
      const d = new Date(`${k}T12:00:00`);
      const label = isToday ? t.today : k === yday ? t.yesterday : d.toLocaleDateString(lang, { weekday: "short", day: "numeric", month: "short" });
      const gas = list.filter((r) => r.unit === "m³").reduce((a, r) => a + r.amount, 0);
      const kwh = list.filter((r) => r.unit === "kWh").reduce((a, r) => a + r.amount, 0);
      const cost = list.reduce((a, r) => a + (r.cost || 0), 0);
      const burn = list.filter((r) => !r.is_ac).reduce((a, r) => a + r.on_s, 0);
      const parts = [`${list.length} ${t.run_count}`];
      if (burn) parts.push(`${t.boiler} ${fmtDur(burn)}`);
      if (gas) parts.push(`${gas.toFixed(2)} m³`);
      if (kwh) parts.push(`${kwh.toFixed(2)} kWh`);
      const head = `<tr class="day" data-act="run-day" data-value="${isToday ? `-${k}` : k}">
        <td colspan="5"><ha-icon icon="${open ? "mdi:chevron-down" : "mdi:chevron-right"}"></ha-icon> <b>${label}</b> <span class="sub">${parts.join(" · ")}</span></td>
        <td><div class="amt">${money(cost)}</div></td></tr>`;
      return head + (open ? list.map(row).join("") : "");
    });
    const th = (key, label) => {
      const on = sort.key === key;
      const arrow = on ? (sort.dir === 1 ? " ▲" : " ▼") : "";
      return `<th class="sortable ${on ? "on" : ""}" data-act="run-sort" data-value="${key}">${label}${arrow}</th>`;
    };
    const sel = (act, cur, opts, label) => `<label class="flt"><span>${label}</span><select data-act="${act}">${opts
      .map(([v, n]) => `<option value="${esc(v)}" ${v === cur ? "selected" : ""}>${esc(n)}</option>`).join("")}</select></label>`;
    const chips = `<div class="filters">
      ${sel("run-period", period, [["all", t.run_p_all], ["today", t.today], ["yesterday", t.yesterday], ["d7", t.run_p_7], ["d30", t.run_p_30]], t.run_period)}
      ${sel("run-device", filter, [["all", t.run_all], ...devices], t.run_device)}
      ${sel("run-kind", kindF, [["all", t.run_all], ["heating", t.run_heating], ["hot_water", t.run_hot_water], ["mixed", t.run_mixed]], t.run_for)}
    </div>`;
    const tGas = runs.filter((r) => r.unit === "m³").reduce((a, r) => a + r.amount, 0);
    const tKwh = runs.filter((r) => r.unit === "kWh").reduce((a, r) => a + r.amount, 0);
    const tCost = runs.reduce((a, r) => a + (r.cost || 0), 0);
    const tBurn = runs.reduce((a, r) => a + r.on_s, 0);
    const tUse = [tGas ? `${tGas.toFixed(3)} m³` : "", tKwh ? `${tKwh.toFixed(2)} kWh` : ""].filter(Boolean).join("<br>") || "–";
    const foot = `<tfoot><tr><td>${t.run_total} · ${runs.length} ${t.run_count}</td><td>${fmtDur(tBurn)}</td><td></td><td></td><td>${tUse}</td><td><div class="amt">${money(tCost)}</div></td></tr></tfoot>`;
    if (!runs.length) body.push(`<tr><td colspan="6" class="sub">${t.run_none}</td></tr>`);
    const todayRuns = all.filter((r) => dayKey(r.start) === today);
    const todayCost = todayRuns.reduce((a, r) => a + (r.cost || 0), 0);
    const summary = `${t.today}: ${todayRuns.length} ${t.run_count}${todayCost ? ` · ${money(todayCost)}` : ""}`;
    return this._section("runs", t.runs, `
      <div class="card usage runs">${chips}<table>
        <thead><tr>${th("start", t.run_start)}${th("on_s", t.run_time)}${th("device", t.run_device)}${th("kind", t.run_for)}${th("amount", t.run_use)}${th("cost", t.run_cost)}</tr></thead>
        <tbody>${body.join("")}</tbody>${foot}</table>
        ${flat && sortedAll.length > limit ? `<button class="more" data-act="run-more">${t.run_more} (${sortedAll.length - limit})</button>` : ""}
        <div class="note">${t.runs_hint}</div></div>`, summary);
  }

  _renderMeter(h) {
    const id = h.entities?.meter_reading;
    const st = this._st(id);
    if (!st) return "";
    const t = this._t;
    const last = num(st.state);
    const msg = this._meterMsg ? `<div class="meter-msg ${this._meterMsg.ok ? "ok" : "bad"}">${esc(this._meterMsg.text)}</div>` : "";
    return `<div class="meter">
        <label for="meter"><ha-icon icon="mdi:meter-gas-outline"></ha-icon>${t.meter}</label>
        <input id="meter" type="text" inputmode="decimal" autocomplete="off" data-entity="${id}"
          placeholder="${last !== null ? esc(last.toFixed(3)) : ""}">
        <button class="btn primary" data-act="meter" data-entity="${id}">${t.meter_save}</button>
      </div>
      <div class="note">${t.meter_hint}</div>${msg}`;
  }

  _tile(icon, label, value, extra = "") {
    return `<div class="stat"><ha-icon icon="${icon}"></ha-icon><div><div class="stat-label">${esc(label)}</div><div class="stat-val">${esc(value)}${extra}</div></div></div>`;
  }

  /* Humidity of the rooms HeatWise follows (heated or only watched), with the mould risk. */
  _renderHumidity(h) {
    const rooms = Object.entries(this._st(h.entities.decision)?.attributes?.humidity || {})
      .filter(([, r]) => r && r.humidity !== null && r.humidity !== undefined);
    if (!rooms.length) return "";
    const t = this._t;
    const chips = rooms.map(([name, r]) => {
      const cls = r.risk ? "bad" : r.damp ? "warn" : "";
      const icon = r.risk ? "mdi:water-percent-alert" : "mdi:water-percent";
      // HeatWise reports these in °C: show them in the unit set in Home Assistant
      const shown = (c) => (this._fahrenheit ? c * 9 / 5 + 32 : c);
      const temp = r.temperature !== null && r.temperature !== undefined ? ` · ${fmtT(shown(r.temperature))}` : "";
      const title = r.dew_point !== null && r.dew_point !== undefined ? `${t.dew_point} ${fmtT(shown(r.dew_point))}` : "";
      return `<span class="bat hum ${cls}" title="${esc(title)}"><ha-icon icon="${icon}"></ha-icon>${esc(name)}<b>${Math.round(r.humidity)}%${temp}</b></span>`;
    });
    const risky = rooms.filter(([, r]) => r.risk).length;
    return this._section("humidity", t.humidity, `<div class="card bats">${chips.join("")}</div>`,
      risky ? `<span class="bad">${risky} ${esc(t.mould_risk)}</span>` : `${rooms.length}`);
  }

  _renderBatteries(h) {
    const list = (h.batteries || []).map((b) => ({ ...b, st: this._st(b.entity) })).filter((b) => b.st);
    if (!list.length) return "";
    const t = this._t;
    const low = new Set(this._st(h.entities.decision)?.attributes?.low_battery || []);
    const chips = list.map((b) => {
      const isBinary = b.entity.startsWith("binary_sensor.");
      const v = num(b.st.state);
      const bad = low.has(b.entity) || (isBinary && b.st.state === "on");
      const level = isBinary ? (b.st.state === "on" ? t.low_battery : "OK") : v === null ? "–" : `${Math.round(v)}%`;
      const step = v === null ? 50 : Math.max(10, Math.min(100, Math.round(v / 10) * 10));
      const icon = bad ? "mdi:battery-alert-variant-outline" : isBinary ? "mdi:battery" : step >= 100 ? "mdi:battery" : `mdi:battery-${step}`;
      return `<span class="bat ${bad ? "bad" : ""}"><ha-icon icon="${icon}"></ha-icon>${esc(b.name)}<b>${esc(level)}</b></span>`;
    });
    const lowCount = list.filter((b) => low.has(b.entity)).length;
    return this._section("batteries", t.batteries, `<div class="card bats">${chips.join("")}</div>`,
      lowCount ? `<span class="bad">${lowCount} ${t.low_battery.toLowerCase()}</span>` : `${list.length}`);
  }

  /* The people of the house or of a room, with where they are. */
  _people(zone) {
    const list = zone.people || [];
    if (!list.length) return "";
    const t = this._t;
    const icons = { home: "mdi:home-account", arriving: "mdi:car-arrow-left", nearby: "mdi:map-marker-radius-outline", away: "mdi:account-arrow-right-outline", unknown: "mdi:help-circle-outline" };
    const cls = { home: "ok", arriving: "heat", nearby: "cool", away: "", unknown: "" };
    const chips = list.map((p) => {
      const st = this._st(p.entity);
      const name = st?.attributes?.friendly_name || p.name;
      const pic = st?.attributes?.entity_picture;
      const avatar = pic
        ? `<img class="avatar" src="${esc(pic)}" alt="">`
        : `<span class="avatar">${esc((name || "?").trim().charAt(0).toUpperCase())}</span>`;
      let label = t.people[p.status] || t.people.unknown;
      if (p.status === "away" && p.place) label = p.place;
      const km = p.km !== null && p.km !== undefined && p.status !== "home" ? ` · ${p.km < 10 ? p.km.toFixed(1) : Math.round(p.km)} km` : "";
      return `<span class="person ${cls[p.status] || ""}" title="${esc(name)}: ${esc(label)}">${avatar}<span class="pname">${esc(name)}</span><span class="pstat"><ha-icon icon="${icons[p.status] || icons.unknown}"></ha-icon>${esc(label)}${esc(km)}</span></span>`;
    });
    return `<div class="people">${chips.join("")}</div>`;
  }

  _renderZone(zone, da = {}) {
    const st = this._st(zone.climate);
    const a = st?.attributes || {};
    const cur = num(a.current_temperature);
    const target = this._targetOf(zone);
    const behind = cur !== null && target !== null && cur < target - (this._fahrenheit ? 0.5 : 0.3);
    const heating = a.hvac_action === "heating";
    const r = REASON_ICONS[a.reason] || null;
    return `<div class="card zone ${heating ? "heating" : ""} ${behind ? "cold" : ""}">
      <div class="head">
        <ha-icon icon="${ICONS[zone.kind] || ICONS.trv}"></ha-icon>
        <span class="name">${esc(zone.name)}</span>
        ${this._actionBadge(st)}
        ${this._powerBtn(zone, st)}
      </div>
      <div class="zone-row">
        <div class="zone-now">${fmtT(cur)}</div>
        ${this._tempControl(zone)}
      </div>
      <div class="why ${r ? r[1] : ""}"><ha-icon icon="${r ? r[0] : "mdi:information-outline"}"></ha-icon><span>${esc(a.explanation || "")}</span></div>
      ${this._people(zone)}
      ${this._manual(st) ? `<div class="tags">${this._manual(st)}</div>` : ""}
      ${this._presetRow(zone)}
    </div>`;
  }

  /* -------------------------------------------------------------- chart */
  _series(entityId, pick) {
    const rows = this._history?.res?.[entityId] || [];
    const pts = [];
    for (const r of rows) {
      const v = pick(r);
      const ts = (r.lu ?? r.lc) * 1000;
      if (Number.isFinite(ts)) pts.push([ts, v]);
    }
    return pts;
  }

  _renderChart() {
    const t = this._t;
    if (!this._history) return `<div class="empty small">${t.loading}</div>`;
    const ids = this._history.ids;
    const room = this._series(ids.house, (r) => num(r.a?.current_temperature)).filter((p) => p[1] !== null);
    const target = this._series(ids.target, (r) => num(r.s)).filter((p) => p[1] !== null);
    const outdoor = ids.outdoor
      ? this._series(ids.outdoor, (r) => (ids.outdoor.startsWith("weather.") ? num(r.a?.temperature) : num(r.s))).filter((p) => p[1] !== null)
      : [];
    const burner = ids.burner ? this._series(ids.burner, (r) => r.s === "on") : [];
    if (room.length < 2 && target.length < 2) return `<div class="empty small">${t.no_history}</div>`;

    const now = Date.now();
    const x0 = now - 24 * 3600 * 1000;
    const vals = [...room, ...target, ...outdoor].map((p) => p[1]);
    let lo = Math.floor(Math.min(...vals) - 1);
    let hi = Math.ceil(Math.max(...vals) + 1);
    if (hi - lo < 4) hi = lo + 4;
    const W = 1000;
    const H = 200;
    const X = (ts) => ((Math.max(ts, x0) - x0) / (now - x0)) * W;
    const Y = (v) => H - ((v - lo) / (hi - lo)) * H;
    const step = (pts) => {
      if (!pts.length) return "";
      let d = `M${X(pts[0][0]).toFixed(1)},${Y(pts[0][1]).toFixed(1)}`;
      for (let i = 1; i < pts.length; i++) d += ` H${X(pts[i][0]).toFixed(1)} V${Y(pts[i][1]).toFixed(1)}`;
      return d + ` H${W}`;
    };
    const line = (pts) => {
      if (!pts.length) return "";
      return pts.map((p, i) => `${i ? "L" : "M"}${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(" ") + ` L${W},${Y(pts[pts.length - 1][1]).toFixed(1)}`;
    };
    let bands = "";
    for (let i = 0; i < burner.length; i++) {
      if (!burner[i][1]) continue;
      const end = i + 1 < burner.length ? burner[i + 1][0] : now;
      const a = X(burner[i][0]);
      const b = X(end);
      if (b > a) bands += `<rect x="${a.toFixed(1)}" y="0" width="${(b - a).toFixed(1)}" height="${H}" class="band"/>`;
    }
    const grid = [];
    const yl = [];
    const stepY = hi - lo > 10 ? 4 : 2;
    for (let v = Math.ceil(lo / stepY) * stepY; v <= hi; v += stepY) {
      grid.push(`<line x1="0" x2="${W}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}" class="grid"/>`);
      yl.push(`<span class="ylab" style="top:${((Y(v) / H) * 100).toFixed(2)}%">${v}°</span>`);
    }
    const xl = [];
    for (let k = 0; k <= 4; k += this._narrow ? 2 : 1) {
      const ts = x0 + (k * (now - x0)) / 4;
      const label = new Date(ts).toLocaleTimeString(this._hass.language || undefined, { hour: "2-digit", minute: "2-digit" });
      xl.push(`<span class="xlab" style="left:${k * 25}%">${label}</span>`);
    }
    const legend = [
      `<span class="lg"><i class="sw room"></i>${t.room_temp}</span>`,
      `<span class="lg"><i class="sw target"></i>${t.target_line}</span>`,
      outdoor.length ? `<span class="lg"><i class="sw outdoor"></i>${t.outdoor}</span>` : "",
      burner.length ? `<span class="lg"><i class="sw band"></i>${t.burner_on}</span>` : "",
    ].join("");
    return `<div class="legend">${legend}</div>
      <div class="chart">
        <div class="ylabels">${yl.join("")}</div>
        <div class="plot">
          <svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
            <defs><linearGradient id="hwfill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stop-color="var(--primary-color)" stop-opacity=".2"/><stop offset="1" stop-color="var(--primary-color)" stop-opacity="0"/>
            </linearGradient></defs>
            ${bands}${grid.join("")}
            <path d="${line(outdoor)}" class="outdoor"/>
            <path d="${step(target)}" class="target"/>
            ${room.length ? `<path d="${line(room)} L${W},${H} L${X(room[0][0]).toFixed(1)},${H} Z" class="area"/>` : ""}
            <path d="${line(room)}" class="room"/>
          </svg>
          <div class="xlabels">${xl.join("")}</div>
        </div>
      </div>`;
  }
}

const CSS = `
  :host { display:block; min-height:100%; background:var(--primary-background-color); color:var(--primary-text-color);
    --hw-heat: var(--state-climate-heat-color, #ff8a3d); --hw-ac: var(--state-climate-cool-color, #3b9fe8);
    --hw-ok: var(--success-color, #43a047); --hw-warn: var(--warning-color, #f5a623); --hw-bad: var(--error-color, #e53935);
    --hw-radius: var(--ha-card-border-radius, 18px); --hw-soft: color-mix(in srgb, var(--primary-text-color) 6%, transparent);
    font-family: var(--paper-font-body1_-_font-family, inherit); }
  * { box-sizing:border-box; }
  ha-icon { --mdc-icon-size:18px; flex:none; }
  button { font:inherit; color:inherit; }
  .toolbar { display:flex; align-items:center; gap:8px; height:var(--header-height, 56px); padding:0 12px;
    background:var(--app-header-background-color, var(--primary-background-color)); color:var(--app-header-text-color, var(--primary-text-color));
    border-bottom:1px solid var(--divider-color); position:sticky; top:0; z-index:2; }
  .title { display:flex; align-items:center; gap:8px; font-size:20px; font-weight:500; }
  .title ha-icon { color:var(--hw-heat); --mdc-icon-size:24px; }
  .tabs { margin-left:auto; display:flex; gap:4px; padding:3px; border-radius:999px; background:var(--hw-soft); }
  .tab { border:none; background:none; padding:5px 12px; border-radius:999px; cursor:pointer; font-size:14px; }
  .tab.active { background:var(--primary-color); color:var(--text-primary-color, #fff); }
  .content { max-width:1100px; margin:0 auto; padding:14px 16px 32px; display:flex; flex-direction:column; gap:12px; }
  .card { background:var(--ha-card-background, var(--card-background-color)); border-radius:var(--hw-radius);
    border:1px solid var(--ha-card-border-color, var(--divider-color)); box-shadow:var(--ha-card-box-shadow, none); padding:14px 16px; }
  .empty { padding:48px 16px; text-align:center; color:var(--secondary-text-color); }
  .empty.small { padding:28px 8px; }

  /* status row */
  .status { display:flex; flex-wrap:wrap; gap:8px 12px; align-items:center; justify-content:space-between; }
  .pills { display:flex; flex-wrap:wrap; gap:6px; }
  .pill { display:inline-flex; align-items:center; gap:5px; padding:4px 10px 4px 8px; border-radius:999px; font-size:13px; font-weight:500;
    background:var(--hw-soft); color:var(--primary-text-color); }
  .pill ha-icon { --mdc-icon-size:16px; opacity:.85; }
  .pill.ok { background:color-mix(in srgb, var(--hw-ok) 16%, transparent); color:var(--hw-ok); }
  .pill.warn { background:color-mix(in srgb, var(--hw-warn) 16%, transparent); color:var(--hw-warn); cursor:help; }
  .pill.heat { background:color-mix(in srgb, var(--hw-heat) 16%, transparent); color:var(--hw-heat); }
  .pill.ac { background:color-mix(in srgb, var(--hw-ac) 16%, transparent); color:var(--hw-ac); }
  .status-actions { display:flex; gap:8px; align-items:center; flex-wrap:wrap; }
  .btn { border:none; border-radius:999px; padding:7px 14px; font-size:14px; font-weight:500; cursor:pointer; }
  .btn.primary { background:var(--primary-color); color:var(--text-primary-color, #fff); }
  .btn.danger { background:var(--hw-heat); color:#fff; }
  .btn.ghost { background:none; border:1px solid var(--divider-color); }
  .toggle { display:inline-flex; align-items:center; gap:8px; background:none; border:none; cursor:pointer; padding:4px; font-size:14px; }
  .toggle .knob { width:34px; height:20px; border-radius:10px; background:var(--disabled-color, #9e9e9e); position:relative; transition:background .2s; }
  .toggle .knob::after { content:""; position:absolute; top:2px; left:2px; width:16px; height:16px; border-radius:50%; background:#fff; transition:left .2s; }
  .toggle.on .knob { background:var(--primary-color); }
  .toggle.on .knob::after { left:16px; }

  /* shared bits */
  .head { display:flex; align-items:center; gap:8px; font-size:15px; font-weight:500; min-width:0; }
  .head > ha-icon { color:var(--secondary-text-color); }
  .head .name { overflow:hidden; text-overflow:ellipsis; white-space:nowrap; margin-right:auto; }
  .badge { display:inline-flex; align-items:center; gap:3px; font-size:12px; font-weight:500; padding:2px 8px; border-radius:999px;
    background:var(--hw-soft); color:var(--secondary-text-color); }
  .badge ha-icon { --mdc-icon-size:14px; }
  .badge.heating { background:color-mix(in srgb, var(--hw-heat) 18%, transparent); color:var(--hw-heat); }
  .badge.off { opacity:.7; }
  .icon-btn { width:30px; height:30px; border-radius:50%; border:none; background:none; cursor:pointer; display:grid; place-items:center;
    color:var(--disabled-color, #9e9e9e); }
  .icon-btn:hover { background:var(--hw-soft); }
  .icon-btn.on { color:var(--hw-heat); }
  .tags { display:flex; flex-wrap:wrap; gap:6px; }
  .people { display:flex; flex-wrap:wrap; gap:6px; }
  .person { display:inline-flex; align-items:center; gap:6px; font-size:12.5px; padding:2px 9px 2px 2px; border-radius:16px;
    border:1px solid var(--divider-color); color:var(--secondary-text-color); max-width:100%; box-sizing:border-box; }
  .person .avatar { width:22px; height:22px; border-radius:50%; object-fit:cover; flex:0 0 auto; display:inline-flex; align-items:center; justify-content:center;
    background:var(--secondary-background-color, #eee); color:var(--primary-text-color); font-size:11px; font-weight:600; }
  .person .pname { color:var(--primary-text-color); font-weight:500; }
  .person .pstat { display:inline-flex; align-items:center; gap:3px; min-width:0; }
  .person .pstat ha-icon { --mdc-icon-size:14px; }
  .person.ok { border-color:color-mix(in srgb, var(--hw-ok) 45%, var(--divider-color)); }
  .person.ok .pstat { color:var(--hw-ok); }
  .person.heat .pstat { color:var(--hw-heat); }
  .person.cool .pstat { color:var(--hw-ac); }
  .tag { display:inline-flex; align-items:center; gap:5px; font-size:12.5px; padding:3px 9px 3px 7px; border-radius:8px;
    background:var(--hw-soft); color:var(--secondary-text-color); }
  .tag ha-icon { --mdc-icon-size:15px; }
  .tag b { font-weight:500; color:var(--primary-text-color); }
  .tag.heat { background:color-mix(in srgb, var(--hw-heat) 14%, transparent); color:var(--hw-heat); }
  .tag.cool { background:color-mix(in srgb, var(--hw-ac) 14%, transparent); color:var(--hw-ac); }
  .tag.warn { background:color-mix(in srgb, var(--hw-warn) 14%, transparent); color:var(--hw-warn); }
  .tag.ok { background:color-mix(in srgb, var(--hw-ok) 14%, transparent); color:var(--hw-ok); }
  .tag.bad { background:color-mix(in srgb, var(--hw-bad) 14%, transparent); color:var(--hw-bad); }
  .stepper { display:inline-flex; align-items:center; gap:2px; padding:3px; border-radius:999px; background:var(--hw-soft); }
  .stepper button { width:34px; height:34px; border-radius:50%; border:none; background:var(--ha-card-background, var(--card-background-color));
    cursor:pointer; display:grid; place-items:center; box-shadow:0 1px 2px rgba(0,0,0,.12); }
  .stepper button:hover { color:var(--primary-color); }
  .stepper .target { display:flex; flex-direction:column; align-items:center; min-width:64px; line-height:1.05; }
  .stepper .label { font-size:10px; text-transform:uppercase; letter-spacing:.08em; color:var(--secondary-text-color); }
  .stepper .val { font-size:19px; font-weight:600; font-variant-numeric:tabular-nums; }
  .seg { display:flex; gap:2px; padding:3px; border-radius:12px; background:var(--hw-soft); width:100%; }
  .seg button { flex:1 1 0; min-width:0; display:flex; align-items:center; justify-content:center; gap:4px; border:none; background:none;
    padding:6px 4px; border-radius:9px; cursor:pointer; font-size:12.5px; color:var(--secondary-text-color); }
  .seg button span { overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  .seg button ha-icon { --mdc-icon-size:15px; }
  .seg button:hover { color:var(--primary-text-color); }
  .seg button.active { background:var(--primary-color); color:var(--text-primary-color, #fff); font-weight:500; box-shadow:0 1px 3px rgba(0,0,0,.18); }

  /* house */
  .hero { display:flex; flex-direction:column; gap:12px; padding:16px 18px; position:relative; overflow:hidden;
    background:radial-gradient(120% 140% at 0% 0%, color-mix(in srgb, var(--primary-color) 10%, transparent), transparent 60%),
      var(--ha-card-background, var(--card-background-color)); }
  .hero.heating { background:radial-gradient(120% 140% at 0% 0%, color-mix(in srgb, var(--hw-heat) 16%, transparent), transparent 60%),
      var(--ha-card-background, var(--card-background-color)); }
  .hero-top { display:grid; grid-template-columns:1fr minmax(340px, 460px); gap:12px 24px; align-items:center; }
  .hero-main { min-width:0; }
  .hero .head .name { margin-right:0; }
  .hero .head .badge { margin-left:4px; }
  .hero .seg button { flex:1 1 auto; padding:6px 8px; }
  .hero-temp { font-size:56px; font-weight:300; line-height:1; margin:8px 0 6px; letter-spacing:-.03em; font-variant-numeric:tabular-nums; }
  .decision { color:var(--secondary-text-color); font-size:13.5px; line-height:1.35; }
  .hero-side { display:flex; flex-direction:column; align-items:center; gap:10px; }
  .stats { display:flex; flex-wrap:wrap; gap:0; border-top:1px solid var(--divider-color); margin:0 -18px -16px; }
  .stat { flex:1 1 150px; display:flex; gap:10px; align-items:center; padding:10px 16px; border-right:1px solid var(--divider-color); min-width:0; }
  .stat:last-child { border-right:none; }
  .stat ha-icon { color:var(--primary-color); --mdc-icon-size:20px; }
  .stat-label { font-size:11.5px; color:var(--secondary-text-color); white-space:nowrap; }
  .stat-val { font-size:15px; font-weight:600; display:flex; align-items:center; gap:6px; white-space:nowrap; font-variant-numeric:tabular-nums; }
  .live { width:8px; height:8px; border-radius:50%; background:var(--hw-heat); animation:pulse 1.6s infinite; }
  @keyframes pulse { 0%{opacity:1} 50%{opacity:.3} 100%{opacity:1} }

  /* sections */
  .sec { display:flex; align-items:center; gap:6px; width:100%; background:none; border:none; cursor:pointer; padding:8px 2px 0;
    font-size:13px; font-weight:600; text-transform:uppercase; letter-spacing:.07em; color:var(--secondary-text-color); text-align:left; }
  .sec ha-icon { transition:transform .2s; }
  .sec.folded ha-icon { transform:rotate(-90deg); }
  .sec .sec-extra { margin-left:auto; text-transform:none; letter-spacing:0; font-weight:400; font-size:12.5px; }
  .sec .sec-extra .bad { color:var(--hw-bad); font-weight:500; }
  .sec:hover { color:var(--primary-text-color); }
  .usage table { width:100%; border-collapse:collapse; }
  .usage th, .usage td { padding:10px 8px; text-align:right; border-bottom:1px solid var(--divider-color); }
  .usage thead th { font-size:12px; font-weight:500; color:var(--secondary-text-color); text-transform:uppercase; letter-spacing:.05em; }
  .usage tbody th { text-align:left; font-weight:500; white-space:nowrap; }
  .usage tbody th ha-icon { --mdc-icon-size:18px; color:var(--primary-color); margin-right:8px; vertical-align:-3px; }
  .usage .amt { font-size:17px; font-weight:500; }
  .usage .sub { font-size:12px; color:var(--secondary-text-color); }
  .usage .muted { color:var(--secondary-text-color); }
  .usage tr.total th, .usage tr.total .amt { color:var(--hw-heat); }
  .usage tr:last-child th, .usage tr:last-child td { border-bottom:none; }
  .usage .note { font-size:12px; color:var(--secondary-text-color); margin-top:10px; }
  .runs { overflow-x:auto; }
  .runs th, .runs td { text-align:left; white-space:nowrap; vertical-align:top; }
  .runs td:nth-child(4) { white-space:normal; min-width:140px; }
  .runs td:nth-child(5), .runs td:nth-child(6), .runs th:nth-child(5), .runs th:nth-child(6) { text-align:right; }
  .runs ha-icon { --mdc-icon-size:18px; color:var(--secondary-text-color); }
  .runs tr.clickable { cursor:pointer; }
  .runs tr.segs td { white-space:normal; background:var(--secondary-background-color); font-size:13px; }
  .runs tr.segs span { display:inline-block; margin:2px 10px 2px 0; }
  .runs tr.day td { background:var(--secondary-background-color); cursor:pointer; white-space:normal; }
  .runs tr.day ha-icon { --mdc-icon-size:18px; }
  .runs th.sortable { cursor:pointer; user-select:none; }
  .runs th.sortable.on { color:var(--primary-color); }
  .runs .filters { display:flex; flex-wrap:wrap; gap:10px; margin-bottom:10px; }
  .runs .flt { display:flex; flex-direction:column; font-size:12px; color:var(--secondary-text-color); gap:2px; }
  .runs .flt select { font:inherit; font-size:14px; padding:4px 8px; border-radius:8px; border:1px solid var(--divider-color); background:var(--card-background-color); color:var(--primary-text-color); }
  .runs tfoot td { border-top:2px solid var(--divider-color); font-weight:600; white-space:nowrap; text-align:left; }
  .runs tfoot td:nth-child(5), .runs tfoot td:nth-child(6) { text-align:right; }
  .runs .chips { display:flex; flex-wrap:wrap; gap:6px; margin-bottom:10px; }
  .runs .chip { background:none; border:1px solid var(--divider-color); border-radius:16px; padding:4px 12px; font:inherit; font-size:13px; color:var(--primary-text-color); cursor:pointer; }
  .runs .chip.on { background:var(--primary-color); border-color:var(--primary-color); color:var(--text-primary-color, #fff); }
  .runs .live { color:var(--warning-color, #e6a700); }
  .runs .more { margin-top:10px; background:none; border:1px solid var(--divider-color); border-radius:8px; padding:6px 12px; color:var(--primary-color); cursor:pointer; font:inherit; }
  .usage tr.extra th, .usage tr.extra .amt { color:var(--secondary-text-color); font-weight:400; }
  .usage tr.total th, .usage tr.total td { border-bottom:1px solid var(--divider-color); }
  .meter { display:flex; flex-wrap:wrap; align-items:center; gap:8px; margin-top:14px; padding-top:12px; border-top:1px solid var(--divider-color); }
  .meter label { font-weight:500; display:flex; align-items:center; gap:8px; margin-right:auto; }
  .meter label ha-icon { --mdc-icon-size:18px; color:var(--primary-color); }
  .meter input { width:130px; padding:8px 10px; border-radius:8px; border:1px solid var(--divider-color);
    background:var(--secondary-background-color); color:var(--primary-text-color); font:inherit; text-align:right; }
  .meter input:focus { outline:none; border-color:var(--primary-color); }
  .meter-msg { font-size:13px; margin-top:6px; }
  .meter-msg.ok { color:var(--success-color, #2e7d32); }
  .meter-msg.bad { color:var(--error-color, #c62828); }
  .grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(250px, 1fr)); gap:12px; }
  .zone { display:flex; flex-direction:column; gap:10px; padding:12px 14px; transition:border-color .2s; }
  .zone.heating { border-color:color-mix(in srgb, var(--hw-heat) 45%, var(--divider-color));
    background:linear-gradient(180deg, color-mix(in srgb, var(--hw-heat) 7%, transparent), transparent 55%), var(--ha-card-background, var(--card-background-color)); }
  .zone.cold:not(.heating) { border-color:color-mix(in srgb, var(--hw-ac) 40%, var(--divider-color)); }
  .zone-row { display:flex; align-items:center; justify-content:space-between; gap:8px; }
  .zone-now { font-size:34px; font-weight:300; line-height:1; letter-spacing:-.02em; font-variant-numeric:tabular-nums; }
  .why { display:flex; gap:6px; align-items:flex-start; font-size:12.5px; color:var(--secondary-text-color); line-height:1.3; min-height:17px; }
  .why ha-icon { --mdc-icon-size:15px; margin-top:1px; }
  .why.heat ha-icon { color:var(--hw-heat); }
  .why.cool ha-icon { color:var(--hw-ac); }
  .why.warn ha-icon { color:var(--hw-warn); }
  .zone .seg { margin-top:auto; }
  .zone .seg button span { display:none; }
  .zone .seg button.active { flex:0 0 auto; padding:6px 10px; }
  .zone .seg button.active span { display:inline; }
  .zone .stepper button { width:30px; height:30px; }
  .zone .stepper .target { min-width:54px; }
  .zone .stepper .val { font-size:17px; }
  .bats { display:flex; flex-wrap:wrap; gap:6px; padding:10px 12px; }
  .bat { display:inline-flex; align-items:center; gap:6px; font-size:13px; padding:4px 10px 4px 7px; border-radius:8px; background:var(--hw-soft); }
  .bat ha-icon { color:var(--hw-ok); }
  .bat b { font-weight:600; font-variant-numeric:tabular-nums; }
  .bat.hum ha-icon { color:var(--info-color, #039be5); }
  .bat.hum.warn ha-icon { color:var(--hw-warn); }
  .bat.bad ha-icon, .bat.bad b { color:var(--hw-bad); }
  .legend { display:flex; flex-wrap:wrap; gap:14px; font-size:13px; color:var(--secondary-text-color); margin-bottom:10px; }
  .lg { display:inline-flex; align-items:center; gap:6px; }
  .sw { width:14px; height:3px; border-radius:2px; display:inline-block; }
  .sw.room { background:var(--primary-color); }
  .sw.target { background:var(--hw-heat); }
  .sw.outdoor { background:var(--secondary-text-color); opacity:.6; }
  .sw.band { height:10px; background:color-mix(in srgb, var(--hw-heat) 25%, transparent); }
  .chart { display:flex; gap:6px; }
  .ylabels { position:relative; width:30px; height:200px; font-size:11px; color:var(--secondary-text-color); }
  .ylab { position:absolute; right:0; transform:translateY(-50%); }
  .plot { flex:1; position:relative; }
  .plot svg { width:100%; height:200px; display:block; overflow:visible; }
  .plot path { fill:none; vector-effect:non-scaling-stroke; stroke-linejoin:round; }
  .plot path.room { stroke:var(--primary-color); stroke-width:2.5; }
  .plot path.area { fill:url(#hwfill); stroke:none; }
  .plot path.target { stroke:var(--hw-heat); stroke-width:2; stroke-dasharray:6 4; }
  .plot path.outdoor { stroke:var(--secondary-text-color); stroke-width:1.5; opacity:.55; }
  .plot .grid { stroke:var(--divider-color); stroke-width:1; vector-effect:non-scaling-stroke; }
  .plot .band { fill:color-mix(in srgb, var(--hw-heat) 18%, transparent); }
  .xlabels { position:relative; height:20px; font-size:11px; color:var(--secondary-text-color); }
  .xlab { position:absolute; top:4px; transform:translateX(-50%); white-space:nowrap; }
  .xlab:first-child { transform:none; }
  .xlab:last-child { transform:translateX(-100%); }
  @media (max-width: 760px) {
    .content { padding:10px 10px 24px; gap:10px; }
    .hero { padding:14px; }
    .hero-top { grid-template-columns:1fr; }
    .hero-temp { font-size:48px; }
    .hero-side { align-items:stretch; }
    .hero-side .stepper { align-self:center; }
    .hero .seg button span { display:none; }
    .hero .seg button.active { flex:0 0 auto; padding:6px 10px; }
    .hero .seg button.active span { display:inline; }
    .usage:not(.runs) th, .usage:not(.runs) td { padding:8px 4px; }
    .usage:not(.runs) .amt { font-size:14px; white-space:nowrap; }
    .usage:not(.runs) .sub, .usage:not(.runs) thead th { white-space:nowrap; font-size:11px; }
    .usage:not(.runs) thead th { letter-spacing:0; }
    .usage:not(.runs) tbody th { white-space:normal; font-size:14px; }
    .usage:not(.runs) tbody th ha-icon { display:none; }
    .stats { margin:0 -14px -14px; }
    .stat { flex-basis:50%; padding:8px 14px; border-bottom:1px solid var(--divider-color); }
    .status-actions { width:100%; justify-content:space-between; }
    .grid { grid-template-columns:1fr; }
  }
`;

if (!customElements.get("heatwise-panel")) customElements.define("heatwise-panel", HeatWisePanel);
