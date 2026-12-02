# Slīdieni: trīs ieraksti no kļūdu žurnāla

Žurnāls glabājas ārpus vides, lai pēc atjaunošanas no rezerves kopijas kļūda neatkārtotos. Teksts oriģinālvalodā (latviešu val., bez diakritiskajām zīmēm). Katrs ieraksts: ko darīja, kas salūza, kāpēc, kā labots.

## [20261127-093815] worker --hc: TUI 'idle' != gatavs; P2/P3 done rc=0 10 s ar 0 failiem (teksts iegaja 'Connect an integration' meklesanas laukaa)  (fixed)
- **Darija:** _run_hc gaidija tikai hc status idle, tad sutija uzdevumu ar send --wait un uzskatija atgriesanos par darba beigam.
- **Salauza:** 2 no 3 hc palaidieniem: hc wait atgriezas uzreiz (status ir idle), rc 0, 0 jauni faili, verified False. TUI sakuma bija atvēris provideru dialogu.
- **Iemesls:** Pienemu, ka idle nozime ievades lauks gatavs; TUI var radit dialogu un joprojam ziņot idle. Un tukšums (0 gajienu) netika uzskatits par kludu (tas pats klusas kludas veids kā p276).
- **Labojums/citadi:** Gatavibas cikls: idle + ekrana teksts 'Ask anything'/'Build auto', ja 'Connect an integration' -> hc keys esc; pec darba parbaude ka hc get turn palielinajies, citadi rc 1 + ekrans err.txt. Pirms tam divas citas kludas: hc vards drikst bt tikai a-z0-9-_. (invalid_params), un hc core ar administratora tiesibam bloke pipe (MK atjaunoja parasta limenii).

## [20261126-100553] Tuksu API atbilzu iemesls nosaukts par rate limit bez pierādijuma; patiesais: reasoning modeli iztērē max_tokens (HTTP 200, completion_tokens=1000, content tuks)  (lesson)
- **Darija:** p276 rezultatus deepseek/mimo interpretēju kā rate limit/transient kludas un tā ierakstīju prognozes #46 slēgšanā un Slidieni ierakstā.
- **Salauza:** Atkartots palaidiens pa vienam ar statusa logosanu parādija, ka kludu nebija: status 200, completion_tokens 1000, tuks teksts (deepseek, glm). Mans 'iemesls' bija minējums, nevis novērojums.
- **Iemesls:** Redzēju tikai tukšu rezultātu un nodomāju par parasto tīkla izskaidrojumu; neparbaudiju usage lauku, kas bija atbildē jau smoke testā (completion_tokens=120=max_tokens).
- **Labojums/citadi:** Pirms iemesla ierakstīšanas pārbaudīt raw atbildi (status, finish_reason, usage). Reasoning modeļiem max_tokens >= 2000 vai izslēgt reasoning; tukša atbilde ar completion_tokens == max_tokens = budžeta izsīkums.

## [20261126-090459] p276 API tulkotaja skripts: HTTP kludas -> tuksa atbilde bez statusa; 3 skripti paraleli; sekojoss palaidiens uzreiz nokrita (NameError) un es to nepamaniju  (lesson+fixed)
- **Darija:** p276_api_translate.py ar chat(), kas jebkuru neveiksmi atgrieza ka tuksu tekstu; palaidu deepseek, mimo, hy3 PARALELI; pec tam labojumu (chat_r) ielikam ar PowerShell String.Replace(a,b,1), un sekojosu palaidienu (p276_seq) nepollēju.
- **Salauza:** deepseek 10/30 un mimo 12/30 ar 17/16 tuksam atbildem izskatijas pec modela kvalitates, bet vienpēdējās probes deva HTTP 200 ar saturu. p276_seq nokrita pec 31 s ar NameError: chat_r is not defined (PS Replace ar 3 argumentiem neielika funkciju).
- **Iemesls:** Klusa kluda: tuksums netika saskaitits un logots ka kluda (tas pats veids ka exp17 20261003). Paralele palaisana ar nezinamu rate limit. Palaidienu neparbaudiju ar status pec 30-60 s.
- **Labojums/citadi:** Katram ārejam izsaukumam logot HTTP statusu un kludas tekstu; tuksa atbilde = kluda ar retry; modeļus pa vienam; failu labot ar Python patch un pec labosanas izpildit ast.parse + 1 sauso izsaukumu; ilgdzivotaju vienmer pollēt pec 30-60 s, lai noķertu tuvlaicigu rc!=0.
