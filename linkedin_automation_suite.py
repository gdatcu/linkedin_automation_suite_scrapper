import tkinter as tk
from tkinter import filedialog, messagebox, ttk, scrolledtext
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import random
import time
import threading
import os
import sys
import logging

# === Functie pentru a determina calea corecta pentru fisiere ===
def get_application_path():
    """ Returneaza calea aplicatiei, functioneaza pentru .py si .exe compilat """
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))

application_path = get_application_path()

# === Configurare Logging ===
def setup_logging():
    log_file_path = os.path.join(application_path, 'automation_log.txt')
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        filename=log_file_path,
        filemode='w'
    )

# === Variabile globale ===
driver = None
stop_event = threading.Event()
continue_event = threading.Event()
main_stop_event = threading.Event() # Un nou event pentru oprirea completa

# ==============================================================================
# --- LOGICA PENTRU EXTRAGEREA COMPANIILOR ---
# ==============================================================================
def run_extractor_logic(email, parola, fisier_input, fisier_output_base, status_var, progress_bar, headless_mode, continue_button, start_button, stop_button):
    global driver
    logging.info("Starting company extraction process...")
    
    start_button.config(state=tk.DISABLED)
    stop_button.config(state=tk.NORMAL)
    continue_button.config(state=tk.DISABLED)
    
    try:
        try:
            df_keywords = pd.read_excel(fisier_input)
            if 'CuvantCheie' not in df_keywords.columns:
                messagebox.showerror("Eroare", "Fișierul Excel de intrare trebuie să conțină coloana 'CuvantCheie'.")
                return
        except Exception as e:
            messagebox.showerror("Eroare", f"Fișier Excel invalid: {e}")
            return

        # Autentificare
        try:
            status_var.set("Pornire browser și autentificare...")
            options = webdriver.ChromeOptions()
            options.add_argument("--start-maximized")
            options.add_argument("--disable-notifications")
            if headless_mode:
                options.add_argument("--headless")
                options.add_argument("--window-size=1920,1080")
            
            driver = webdriver.Chrome(options=options)
            driver.get('https://www.linkedin.com/login')
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, 'username'))).send_keys(email)
            driver.find_element(By.ID, 'password').send_keys(parola)
            driver.find_element(By.XPATH, '//button[@type="submit"]').click()
            WebDriverWait(driver, 60).until(EC.presence_of_element_located((By.XPATH, "//input[contains(@class, 'search-global-typeahead__input')]")))
            logging.info("Authentication successful.")
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la autentificare: {e}")
            return

        total_keywords = len(df_keywords)
        for index, row in df_keywords.iterrows():
            if main_stop_event.is_set():
                status_var.set("Proces oprit complet de utilizator.")
                break
            
            stop_event.clear() # Reseteaza oprirea pentru fiecare keyword
            keyword = row['CuvantCheie']
            current_page = 1
            processed_job_ids = set() 
            all_found_companies_for_keyword = {}
            
            status_var.set(f"({index+1}/{total_keywords}) Cautare joburi pentru: '{keyword}'...")
            logging.info(f"Processing keyword ({index+1}/{total_keywords}): '{keyword}'")
            
            search_box = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//input[contains(@class, 'search-global-typeahead__input')]")))
            search_box.clear()
            search_box.send_keys(keyword)
            search_box.send_keys(Keys.RETURN)
            
            jobs_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[text()='Jobs']")))
            driver.execute_script("arguments[0].click();", jobs_button)
            
            while not stop_event.is_set() and not main_stop_event.is_set():
                status_var.set(f"Pagina {current_page}: Așteptare încărcare rezultate...")
                WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".scaffold-layout__list")))
                time.sleep(2)

                job_list_items = driver.find_elements(By.CSS_SELECTOR, ".scaffold-layout__list-item")
                status_var.set(f"Pagina {current_page}: Găsit {len(job_list_items)} joburi. Se procesează...")
                
                for i, job_item in enumerate(job_list_items):
                    if stop_event.is_set() or main_stop_event.is_set(): break
                    status_var.set(f"Pagina {current_page}: Procesare job {i+1}/{len(job_list_items)}...")
                    
                    job_id = job_item.get_attribute('data-occludable-job-id')
                    if not job_id or job_id in processed_job_ids: continue
                    processed_job_ids.add(job_id)

                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", job_item)
                    time.sleep(0.5); job_item.click(); time.sleep(1.5)
                    details_pane = WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".jobs-details__main-content")))
                    
                    company_name, company_link, location = None, None, None
                    try:
                        company_element = details_pane.find_element(By.CSS_SELECTOR, '.job-details-jobs-unified-top-card__company-name a')
                        company_name = company_element.text
                        raw_link = company_element.get_attribute('href').split('?')[0].strip().rstrip('/')
                        company_link = raw_link.split('/life')[0].split('/jobs')[0]
                    except NoSuchElementException: pass

                    try:
                        location_text = details_pane.find_element(By.CSS_SELECTOR, '.job-details-jobs-unified-top-card__tertiary-description-container').text
                        location = location_text.split('·')[0].strip()
                    except NoSuchElementException: pass

                    if company_name and location and company_link:
                        all_found_companies_for_keyword[company_link] = {'NumeCompanie': company_name.strip(), 'Locatie': location.strip(), 'LinkCompanie': company_link}
                
                if stop_event.is_set() or main_stop_event.is_set(): break

                try:
                    next_button = driver.find_element(By.CSS_SELECTOR, 'button[aria-label="View next page"]')
                    if not next_button.is_enabled(): break
                    
                    status_var.set(f"Pagina {current_page} extrasă. Total unic: {len(all_found_companies_for_keyword)}. Apasă 'Continuă'...")
                    continue_button.config(state=tk.NORMAL)
                    continue_event.clear()
                    
                    while not continue_event.is_set() and not stop_event.is_set() and not main_stop_event.is_set(): time.sleep(0.1)
                    if stop_event.is_set() or main_stop_event.is_set(): break

                    continue_button.config(state=tk.DISABLED)
                    next_button.click()
                    current_page += 1
                except NoSuchElementException:
                    break
            
            if all_found_companies_for_keyword:
                base, ext = os.path.splitext(fisier_output_base)
                safe_keyword = "".join(c for c in keyword if c.isalnum() or c in (' ', '_')).rstrip().replace(' ', '_')
                keyword_output_filename = f"{base}_{safe_keyword}{ext}"
                
                df_output = pd.DataFrame(all_found_companies_for_keyword.values()).sort_values(by='NumeCompanie')
                output_file_path = os.path.join(application_path, keyword_output_filename)
                df_output.to_excel(output_file_path, index=False)
                logging.info(f"Saved {len(df_output)} companies for '{keyword}' to '{keyword_output_filename}'")
        
        if not main_stop_event.is_set() and not stop_event.is_set():
            status_var.set("Toate cuvintele cheie au fost procesate.")
            messagebox.showinfo("Finalizat", "Toate cuvintele cheie din fișier au fost procesate.")

    finally:
        if main_stop_event.is_set():
            status_var.set("Proces oprit complet de utilizator.")
        elif stop_event.is_set():
             status_var.set("Căutarea pentru keyword-ul curent a fost oprită.")
        
        if driver:
            try: driver.quit()
            except: pass
        
        start_button.config(state=tk.NORMAL)
        continue_button.config(state=tk.DISABLED)
        stop_button.config(state=tk.DISABLED)

# ==============================================================================
# --- LOGICA PENTRU TRIMITEREA MESAJELOR ---
# ==============================================================================
def run_sender_logic(email, parola, fisier_companii, mesaj, status_var, progress_bar, headless_mode, start_button, stop_button):
    global driver
    start_button.config(state=tk.DISABLED)
    stop_button.config(state=tk.NORMAL)
    
    try:
        try:
            df_companies = pd.read_excel(fisier_companii)
            if 'NumeCompanie' not in df_companies.columns:
                messagebox.showerror("Eroare", "Fișierul Excel trebuie să conțină coloana 'NumeCompanie'.")
                return
        except Exception as e:
            messagebox.showerror("Eroare", f"Fișier Excel invalid: {e}")
            return
        
        if not mesaj.strip() or len(mesaj.strip()) < 25:
            messagebox.showwarning("Atenție", "Mesajul este gol sau prea scurt (minim 25 caractere).")
            return

        try:
            status_var.set("Pornire browser și autentificare...")
            options = webdriver.ChromeOptions()
            options.add_argument("--start-maximized")
            options.add_argument("--disable-notifications")
            if headless_mode:
                options.add_argument("--headless")
                options.add_argument("--window-size=1920,1080")
            
            driver = webdriver.Chrome(options=options)
            driver.get('https://www.linkedin.com/login')
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, 'username'))).send_keys(email)
            driver.find_element(By.ID, 'password').send_keys(parola)
            driver.find_element(By.XPATH, '//button[@type="submit"]').click()
            WebDriverWait(driver, 60).until(EC.presence_of_element_located((By.XPATH, "//input[contains(@class, 'search-global-typeahead__input')]")))
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la autentificare: {e}")
            return

        total_companies = len(df_companies)
        for index, row in df_companies.iterrows():
            if main_stop_event.is_set():
                break
            
            company_name = row.get('NumeCompanie')
            company_link = row.get('LinkCompanie') 
            
            progress_bar['value'] = (index / total_companies) * 100
            status_var.set(f"({index+1}/{total_companies}) Procesare companie: {company_name}")

            try:
                if company_link and pd.notna(company_link):
                    driver.get(company_link)
                else:
                    search_box = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//input[contains(@class, 'search-global-typeahead__input')]")))
                    search_box.clear()
                    search_box.send_keys(company_name)
                    search_box.send_keys(Keys.RETURN)
                    link_xpath = f"(//span[contains(@class, 'entity-result__title-text')]//span[contains(text(), \"{company_name}\")]/ancestor::a)[1]"
                    company_url = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, link_xpath))).get_attribute('href')
                    driver.get(company_url)
                
                message_button = WebDriverWait(driver, 15).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(@aria-label, 'Message ')] | //button[./span[text()='Message']]")))
                driver.execute_script("arguments[0].click();", message_button)
                
                message_modal = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.CSS_SELECTOR, "div[role='dialog']")))
                
                topic_select = message_modal.find_element(By.ID, "msg-shared-modals-msg-page-modal-presenter-conversation-topic")
                Select(topic_select).select_by_visible_text("Careers")
                
                message_textarea = message_modal.find_element(By.ID, "org-message-page-modal-message")
                message_textarea.send_keys(mesaj)
                
                send_button = message_modal.find_element(By.XPATH, ".//button[contains(., 'Send message')]")
                driver.execute_script("arguments[0].click();", send_button)

                WebDriverWait(driver, 7).until(EC.invisibility_of_element_located(message_modal))
                status_var.set(f"Mesaj trimis cu succes către {company_name}!")
                logging.info(f"SUCCESS: Message sent to {company_name}")

                if index < total_companies - 1:
                    delay = random.randint(5, 40)
                    status_var.set(f"Pauză de {delay} secunde...")
                    time.sleep(delay)

            except Exception as e:
                status_var.set(f"Eroare la {company_name}: {e.__class__.__name__}.")
                logging.error(f"Major error on company {company_name}: {e}", exc_info=True)
                file_path = os.path.join(application_path, "page_source_sender_error.html")
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                driver.get("https://www.linkedin.com/feed/")
                time.sleep(3)

        if not main_stop_event.is_set():
            status_var.set("Proces de trimitere finalizat.")
            messagebox.showinfo("Finalizat", "Toate mesajele au fost procesate!")
            
    finally:
        if main_stop_event.is_set():
            status_var.set("Proces de trimitere oprit de utilizator.")
        
        if driver:
            try: driver.quit()
            except: pass

        start_button.config(state=tk.NORMAL)
        stop_button.config(state=tk.DISABLED)

# ==============================================================================
# --- GUI (INTERFATA GRAFICA) ---
# ==============================================================================
def setup_gui():
    root = tk.Tk()
    root.title("LinkedIn Automation Suite")

    style = ttk.Style(root)
    style.configure('TNotebook.Tab', font=('Calibri', '11', 'bold'))
    notebook = ttk.Notebook(root)
    notebook.pack(pady=10, padx=10, expand=True, fill="both")

    extractor_frame = ttk.Frame(notebook)
    sender_frame = ttk.Frame(notebook)
    notebook.add(extractor_frame, text='1. Extrage Companii')
    notebook.add(sender_frame, text='2. Trimite Mesaje')

    email_var = tk.StringVar()
    pass_var = tk.StringVar()
    
    def create_common_auth_frame(parent):
        auth_frame = ttk.LabelFrame(parent, text="Autentificare LinkedIn")
        auth_frame.pack(fill='x', padx=10, pady=10)
        ttk.Label(auth_frame, text="Email:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        ttk.Entry(auth_frame, textvariable=email_var, width=40).grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(auth_frame, text="Parola:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        ttk.Entry(auth_frame, textvariable=pass_var, show="*", width=40).grid(row=1, column=1, padx=5, pady=5)

    # --- Buton Global de Oprire ---
    stop_button = ttk.Button(root, text="Oprește Procesul Curent", state=tk.DISABLED)

    # --- Tab 1: Extractor ---
    create_common_auth_frame(extractor_frame)
    extractor_io_frame = ttk.LabelFrame(extractor_frame, text="Fișiere și Opțiuni")
    extractor_io_frame.pack(fill='x', padx=10, pady=5)
    
    input_file_var_ext = tk.StringVar()
    ttk.Label(extractor_io_frame, text="Fișier cu Cuvinte Cheie (.xlsx):").grid(row=0, column=0, sticky='w', padx=5, pady=5)
    ttk.Entry(extractor_io_frame, textvariable=input_file_var_ext, width=40, state='readonly').grid(row=0, column=1, padx=5, pady=5)
    ttk.Button(extractor_io_frame, text="...", width=4, command=lambda: input_file_var_ext.set(filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx")]))).grid(row=0, column=2)

    output_file_var_ext = tk.StringVar(value="companii_extrase.xlsx")
    ttk.Label(extractor_io_frame, text="Nume Fișier Salvare (.xlsx):").grid(row=1, column=0, sticky='w', padx=5, pady=5)
    ttk.Entry(extractor_io_frame, textvariable=output_file_var_ext, width=40).grid(row=1, column=1, padx=5, pady=5)
    
    headless_var_ext = tk.BooleanVar()
    ttk.Checkbutton(extractor_io_frame, text="Rulează în fundal (Headless)", variable=headless_var_ext).grid(row=2, column=1, sticky='w', padx=5, pady=5)

    status_var_ext = tk.StringVar(value="Așteptare extragere...")
    progress_ext = ttk.Progressbar(extractor_frame, length=400)
    
    extractor_buttons_frame = ttk.Frame(extractor_frame)
    extractor_buttons_frame.pack(pady=10)

    start_button_ext = ttk.Button(extractor_buttons_frame, text="Pornește Extragerea")
    start_button_ext.pack(side=tk.LEFT, padx=5)
    
    continue_button_ext = ttk.Button(extractor_buttons_frame, text="Continuă Pagina", state=tk.DISABLED, command=continue_event.set)
    continue_button_ext.pack(side=tk.LEFT, padx=5)
    
    stop_keyword_button = ttk.Button(extractor_buttons_frame, text="Oprește Keyword Curent", command=stop_event.set)
    stop_keyword_button.pack(side=tk.LEFT, padx=5)


    start_button_ext.config(command=lambda: threading.Thread(target=run_extractor_logic, args=(
        email_var.get(), pass_var.get(), input_file_var_ext.get(),
        output_file_var_ext.get(), status_var_ext, progress_ext, headless_var_ext.get(),
        continue_button_ext, start_button_ext, stop_button
    ), daemon=True).start())

    ttk.Label(extractor_frame, textvariable=status_var_ext, wraplength=480).pack(pady=5)
    progress_ext.pack(pady=5, padx=10, fill='x')

    # --- Tab 2: Sender ---
    create_common_auth_frame(sender_frame)
    sender_io_frame = ttk.LabelFrame(sender_frame, text="Fișiere, Mesaj și Opțiuni")
    sender_io_frame.pack(fill='x', padx=10, pady=5)
    
    input_file_var_send = tk.StringVar()
    ttk.Label(sender_io_frame, text="Fișier cu Companii (.xlsx):").grid(row=0, column=0, sticky='w', padx=5, pady=5)
    ttk.Entry(sender_io_frame, textvariable=input_file_var_send, width=40, state='readonly').grid(row=0, column=1, padx=5, pady=5)
    ttk.Button(sender_io_frame, text="...", width=4, command=lambda: input_file_var_send.set(filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx")]))).grid(row=0, column=2)

    ttk.Label(sender_io_frame, text="Text Mesaj:").grid(row=1, column=0, sticky='nw', padx=5, pady=5)
    msg_text_widget = scrolledtext.ScrolledText(sender_io_frame, width=45, height=8, wrap=tk.WORD)
    msg_text_widget.grid(row=1, column=1, columnspan=2, padx=5, pady=5)

    headless_var_send = tk.BooleanVar()
    ttk.Checkbutton(sender_io_frame, text="Rulează în fundal (Headless)", variable=headless_var_send).grid(row=2, column=1, sticky='w', padx=5, pady=5)

    status_var_send = tk.StringVar(value="Așteptare trimitere...")
    progress_send = ttk.Progressbar(sender_frame, length=400)
    
    start_button_send = ttk.Button(sender_frame, text="Pornește Trimiterea")
    start_button_send.pack(pady=10)
    start_button_send.config(command=lambda: threading.Thread(target=run_sender_logic, args=(
        email_var.get(), pass_var.get(), input_file_var_send.get(),
        msg_text_widget.get("1.0", tk.END), status_var_send, progress_send, headless_var_send.get(),
        start_button_send, stop_button
    ), daemon=True).start())
    
    ttk.Label(sender_frame, textvariable=status_var_send, wraplength=480).pack(pady=5)
    progress_send.pack(pady=5, padx=10, fill='x')
    
    def stop_all_processes():
        status_var_ext.set("Oprire completă solicitată...")
        status_var_send.set("Oprire completă solicitată...")
        main_stop_event.set()
        stop_event.set()
        continue_event.set() 
        
    stop_button.config(command=stop_all_processes)
    stop_button.pack(pady=5)
    
    def on_closing():
        if messagebox.askokcancel("Ieșire", "Ești sigur că vrei să închizi? Orice proces activ va fi oprit."):
            main_stop_event.set()
            stop_event.set()
            continue_event.set()
            time.sleep(0.5)
            if driver:
                try: driver.quit()
                except: pass
            root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    setup_logging()
    setup_gui()

