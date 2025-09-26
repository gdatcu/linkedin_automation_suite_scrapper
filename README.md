# LinkedIn Automation Suite - Ghid de Utilizare

## 📜 Descriere Generală

**LinkedIn Automation Suite** este o aplicație desktop concepută pentru a automatiza două procese cheie pe LinkedIn:
1.  **Extragerea de Companii:** Caută joburi pe baza unor cuvinte cheie (ex: "Python", "QA Engineer") și extrage o listă de companii unice care au postat anunțuri, salvându-le în fișiere Excel separate.
2.  **Trimiterea de Mesaje:** Contactează automat companiile dintr-o listă predefinită cu un mesaj standard, selectând subiectul "Careers".

Aplicația este construită pentru a fi cât mai robustă și interactivă, oferind utilizatorului control deplin asupra proceselor.

---

## ⚙️ Capabilități

### Tab 1: Extrage Companii
- **Căutare după Cuvinte Cheie Multiple:** Procesează o listă de cuvinte cheie dintr-un fișier Excel.
- **Extragere Pagină cu Pagină:** Vă permite să controlați câte pagini de rezultate doriți să procesați pentru fiecare cuvânt cheie.
- **Salvare în Fișiere Separate:** Salvează automat companiile extrase în fișiere Excel distincte pentru fiecare cuvânt cheie (ex: `companii_extrase_Python.xlsx`).
- **Date Extrase:** Colectează Numele Companiei, Locația și Link-ul direct către pagina LinkedIn a companiei.
- **Eliminarea Duplicatelor:** Asigură o listă finală curată, fără companii duplicate.
- **Control Detaliat:** Puteți opri extragerea pentru cuvântul cheie curent și trece la următorul, sau puteți opri complet procesul în orice moment.

### Tab 2: Trimite Mesaje
- **Contactare pe Bază de Listă:** Citește o listă de companii dintr-un fișier Excel (generat la pasul 1 sau creat manual).
- **Navigare Inteligentă:** Navighează direct la pagina companiei folosind link-ul, dacă este disponibil, pentru precizie maximă.
- **Mesaj Personalizat:** Permite compunerea unui mesaj standard care va fi trimis tuturor companiilor.
- **Subiect Automat:** Selectează automat subiectul "Careers" în fereastra de mesaj.
- **Verificarea Trimiterii:** Confirmă dacă mesajul a fost trimis cu succes și înregistrează în log orice eșec.
- **Comportament Uman:** Folosește pauze aleatorii între mesaje pentru a reduce riscul de a fi blocat.

---

## 🚀 Ghid de Utilizare

### Pasul 1: Pregătirea Inițială (se face o singură dată)

1.  **Instalare Google Chrome:** Asigurați-vă că aveți browser-ul Google Chrome instalat pe calculator.
2.  **Plasare ChromeDriver:**
    * Asigurați-vă că fișierul `chromedriver.exe` se află **în același folder** cu fișierul executabil al aplicației (`LinkedInAutomationSuite.exe`).
    * **Important:** Versiunea `chromedriver.exe` trebuie să corespundă versiunii browser-ului Google Chrome instalat.

### Pasul 2: Utilizarea Tab-ului "Extrage Companii"

1.  **Creați Fișierul de Intrare:**
    * Creați un fișier Excel (ex: `keywords.xlsx`).
    * În prima celulă (A1), scrieți antetul `CuvantCheie`.
    * Pe rândurile de mai jos, adăugați toate rolurile sau tehnologiile pe care doriți să le căutați.
2.  **Porniți Aplicația:** Rulați fișierul `LinkedInAutomationSuite.exe`.
3.  **Completați Datele:**
    * Introduceți email-ul și parola de LinkedIn.
    * La "Fișier cu Cuvinte Cheie", selectați fișierul Excel creat la punctul 1.
    * Lăsați numele de bază pentru salvare (`companii_extrase.xlsx`) sau modificați-l.
4.  **Rulați Procesul:**
    * Apăsați **"Pornește Extragerea"**.
    * După ce prima pagină este procesată, aplicația se va opri. Puteți alege:
        * **"Continuă Pagina":** Pentru a trece la pagina următoare de rezultate.
        * **"Oprește Keyword Curent":** Pentru a salva datele colectate pentru cuvântul cheie curent și a trece la următorul din fișierul Excel.
        * **"Oprește Tot Procesul":** Pentru a opri complet orice operațiune.
5.  **Rezultate:** La finalul procesului, veți găsi în folderul aplicației fișiere Excel separate pentru fiecare cuvânt cheie procesat.

### Pasul 3: Utilizarea Tab-ului "Trimite Mesaje"

1.  **Selectați Fișierul:** În Tab-ul 2, la "Fișier cu Companii", selectați unul dintre fișierele Excel generate la pasul anterior.
2.  **Compuneți Mesajul:** Scrieți în caseta de text mesajul pe care doriți să-l trimiteți.
3.  **Porniți Trimiterea:** Apăsați butonul **"Pornește Trimiterea"**. Scriptul va parcurge lista și va contacta fiecare companie.

---

## ⚙️ Opțiuni Suplimentare
- **Rulează în fundal (Headless):** Dacă bifați această căsuță, browser-ul Chrome va rula invizibil, permițându-vă să lucrați la altceva. Procesul poate fi și puțin mai rapid. Debifați căsuța dacă doriți să urmăriți vizual ce face scriptul.

---

## 🛠️ Depanare (Troubleshooting)

-   **Erori la pornire:** Asigurați-vă că versiunea `chromedriver.exe` se potrivește cu cea a browser-ului Google Chrome și că se află în același folder cu aplicația.
-   **Procesul se blochează la autentificare:** LinkedIn poate afișa uneori o verificare de securitate (puzzle). Rezolvați manual puzzle-ul în fereastra browser-ului, iar scriptul ar trebui să continue automat (are un timp de așteptare de 60 de secunde).
-   **Erori neașteptate:** Verificați fișierul `automation_log.txt` (creat în același folder) pentru mesaje de eroare detaliate. Dacă o eroare persistă, este posibil ca LinkedIn să-și fi actualizat structura paginii.

---

## ⚠️ Notă despre Mentenanabilitate

LinkedIn își actualizează constant platforma pentru a preveni automatizarea. Acest lucru înseamnă că, ocazional, scriptul **va înceta să funcționeze** deoarece elementele de pe pagină (butoane, link-uri) își schimbă structura.

Scriptul a fost construit pentru a fi cât mai rezistent posibil, dar va necesita **actualizări periodice** pentru a rămâne funcțional.