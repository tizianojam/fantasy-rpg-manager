import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
from datetime import datetime
import feedparser
import requests
from bs4 import BeautifulSoup
import json
import os
import re
from gtts import gTTS
from io import BytesIO
from pygame import mixer
import subprocess
import pygame
import numpy as np
import wave
import pyttsx3
import cv2
from PIL import Image, ImageDraw, ImageFont
import time
import threading
import googleapiclient
class ForexAnalysisGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Tool Notiziari")
        self.root.geometry("1000x700")
        
        # Initialize audio player
        mixer.init()
        
        # Configure initial variables
        self.feeds_file = "rss_feeds.json"
        self.input_file = "notizie_macro.txt"
        self.output_file = "MAJOR_ANALISYS.txt"
        self.audio_file = "notizie_audio.txt"
        self.output_vfile = "notizie.mp4"
        self.audio_file_mixed = "notizie_mixate.wav"
        self.feeds = self.load_feeds()
        
        # Verify that the input file exists and is accessible
        try:
            with open(self.input_file, "a+", encoding="utf-8") as file:
                pass
        except PermissionError:
            messagebox.showerror("Errore", f"Permessi insufficienti per accedere a '{self.input_file}'.\nEsegui il programma come amministratore.")
            self.root.destroy()
            return
        except Exception as e:
            messagebox.showerror("Errore", f"Impossibile inizializzare '{self.input_file}': {e}")
            self.root.destroy()
            return

        # Configure style
        style = ttk.Style()
        style.configure('TButton', padding=10)
        style.configure('Header.TLabel', font=('Helvetica', 12, 'bold'))
        
        # Create main frame
        main_frame = ttk.Frame(root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Header
        header_label = ttk.Label(
            main_frame,
            text="Tool Notiziari RSS",
            style='Header.TLabel'
        )
        header_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Create main tab
        main_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(main_tab, text="Main Operations")
        
        # Create feeds management tab
        feeds_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(feeds_tab, text="RSS Feeds Management")
        
        # Create news content tab
        content_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(content_tab, text="Leggi Notizie")
        
        # Create audio player tab
        audio_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(audio_tab, text="Gestisci ")
        
        
        # Main tab content
        buttons_frame = ttk.Frame(main_tab)
        buttons_frame.grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # Configuration frame for news settings
        config_frame = ttk.Frame(main_tab)
        config_frame.grid(row=1, column=0, columnspan=2, pady=(0, 20))

        # Max news count
        ttk.Label(config_frame, text="Numero massimo di notizie:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.max_news_var = tk.IntVar(value=10)
        ttk.Entry(config_frame, textvariable=self.max_news_var, width=5).grid(row=0, column=1, padx=5)

        # Max words per news
        ttk.Label(config_frame, text="Numero massimo di parole per notizia:").grid(row=0, column=2, sticky=tk.W, padx=5)
        self.max_words_var = tk.IntVar(value=50)
        ttk.Entry(config_frame, textvariable=self.max_words_var, width=5).grid(row=0, column=3, padx=5)
        
        self.collect_button = ttk.Button(
            buttons_frame,
            text="Raccogli Notizie",
            command=self.start_collection
        )
        self.collect_button.grid(row=0, column=0, padx=10)
        
        self.analyze_button = ttk.Button(
            buttons_frame,
            text="Analizza e Genera Bias",
            command=self.start_analysis
        )
        self.analyze_button.grid(row=0, column=1, padx=10)
        
        self.audio_button = ttk.Button(
            buttons_frame,
            text="Elabora Audio",
            command=self.call_mix_audio
        )
        self.audio_button.grid(row=0, column=2, padx=10)
        
        self.audio2_button = ttk.Button(
            buttons_frame,
            text="Elabora Video",
            command=self.call_mix_video
        )
        self.audio2_button.grid(row=0, column=3, padx=10)

        self.notiziario_button = ttk.Button(
            buttons_frame,
            text="Pubblica il Notiziario",
            command=self.notiziario
        )
        self.notiziario_button.grid(row=0, column=4, padx=10)

        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress = ttk.Progressbar(
            main_tab,
            length=400,
            mode='indeterminate',
            variable=self.progress_var
        )
        self.progress.grid(row=2, column=0, columnspan=2, pady=(0, 20))
        
        # Log area
        self.log_area = scrolledtext.ScrolledText(
            main_tab,
            width=70,
            height=20,
            wrap=tk.WORD
        )
        self.log_area.grid(row=3, column=0, columnspan=2, pady=(0, 20))
        
        # Feeds tab content
        feeds_frame = ttk.Frame(feeds_tab)
        feeds_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        feeds_list_frame = ttk.Frame(feeds_frame)
        feeds_list_frame.grid(row=0, column=0, pady=(0, 10), sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.feeds_listbox = tk.Listbox(
            feeds_list_frame,
            width=70,
            height=10
        )
        self.feeds_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        feeds_scrollbar = ttk.Scrollbar(
            feeds_list_frame,
            orient=tk.VERTICAL,
            command=self.feeds_listbox.yview
        )
        feeds_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.feeds_listbox.configure(yscrollcommand=feeds_scrollbar.set)
        
        feed_input_frame = ttk.Frame(feeds_frame)
        feed_input_frame.grid(row=1, column=0, pady=(10, 0), sticky=(tk.W, tk.E))
        
        self.feed_entry = ttk.Entry(feed_input_frame, width=60)
        self.feed_entry.grid(row=0, column=0, padx=(0, 10))
        
        feed_buttons_frame = ttk.Frame(feeds_frame)
        feed_buttons_frame.grid(row=2, column=0, pady=(10, 0))
        
        ttk.Button(
            feed_buttons_frame,
            text="Aggiungi Feed",
            command=self.add_feed
        ).grid(row=0, column=0, padx=5)
        
        ttk.Button(
            feed_buttons_frame,
            text="Rimuovi Feed",
            command=self.remove_feed
        ).grid(row=0, column=1, padx=5)
        
        ttk.Button(
            feed_buttons_frame,
            text="Modifica Feed",
            command=self.edit_feed
        ).grid(row=0, column=2, padx=5)
        
        ttk.Button(
            feed_buttons_frame,
            text="Testa Feed",
            command=self.test_feed
        ).grid(row=0, column=3, padx=5)
        
        # Content tab for reading news
        self.news_content = scrolledtext.ScrolledText(
            content_tab,
            width=70,
            height=20,
            wrap=tk.WORD
        )
        self.news_content.grid(row=0, column=0, pady=(0, 20))
        self.load_news_content()
        
        # Audio tab for playing audio
        audio_controls = ttk.Frame(audio_tab)
        audio_controls.grid(row=0, column=0, pady=(0, 20))
        
        ttk.Button(
            audio_controls,
            text="Play",
            command=self.play_audio
        ).grid(row=0, column=0, padx=5)
        
        ttk.Button(
            audio_controls,
            text="Stop",
            command=self.stop_audio
        ).grid(row=0, column=1, padx=5)
        
        
        ttk.Button(
            audio_controls,
            text="Play Video (Q per stoppare)",
            command=self.play_video
        ).grid(row=0, column=2, padx=5)
        


        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Pronto")
        self.status_bar = ttk.Label(
            main_frame,
            textvariable=self.status_var,
            relief=tk.SUNKEN
        )
        self.status_bar.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        # Configure grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Populate feeds listbox
        self.update_feeds_listbox()
    def analizza_notizie_e_generare_bias(self):
        with open(self.input_file, "r", encoding="utf-8") as file:
            notizie = file.read()
            
        self.log_message(f"Lunghezza del testo inviato a Ollama: {len(notizie)} caratteri")

        prompt = f"riporta in italiano tutto il testo, eliminando doppioni, senza frasi fuori contesto, senza aggiungere tuoi commenti : {notizie}"

        url = "http://localhost:11434/api/generate"
        headers = {"Content-Type": "application/json"}

        payload = {
            "model": "gemma2:9b-instruct-q4_K_M",
            "prompt": prompt,
            "stream": False
        }

        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            risultato = response.json().get("response", "").strip()
            risultato = self.pulisci_testo2(risultato)
            with open(self.output_file, "w", encoding="utf-8") as output:
                output.write(risultato)             

            self.log_message(f"Bias generati e salvati in {self.output_file}")
            
        except requests.exceptions.RequestException as e:
            self.log_message(f"Errore durante la richiesta all'API Ollama: {e}")
            raise
    def notiziario(self):
        """
        Upload the generated news video to YouTube using the YouTube Data API.
        """
        self.log_message("Avvio caricamento del notiziario su YouTube...")
        self.output_vfile = "notizie.mp4"
        
        import os
        import google.oauth2.credentials
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.auth.transport.requests import Request
        import pickle
        from datetime import datetime
        
        # API information
        api_key = 'AIzaSyDYKHahfh3v0g8ZJe74Zg1r5nq8VVNklU0'
        api_service_name = "youtube"
        api_version = "v3"
        client_secrets_file = "client_secret.json"
        scopes = ["https://www.googleapis.com/auth/youtube.upload"]
        
        # Check if video file exists
        if not os.path.exists(self.output_vfile):
            self.log_message(f"Errore: File video non trovato - {self.output_vfile}")
            messagebox.showerror("Errore", f"File video non trovato: {self.output_vfile}")
            return
        
        # Authentication
        credentials = None
        
        # Check if we have saved credentials
        if os.path.exists('token.pickle'):
            self.log_message("Caricamento credenziali salvate...")
            with open('token.pickle', 'rb') as token:
                credentials = pickle.load(token)
        
        # If there are no valid credentials, authenticate
        if not credentials or not credentials.valid:
            if credentials and credentials.expired and credentials.refresh_token:
                self.log_message("Aggiornamento credenziali scadute...")
                credentials.refresh(Request())
            else:
                self.log_message("Avvio autenticazione OAuth...")
                try:
                    flow = InstalledAppFlow.from_client_secrets_file(client_secrets_file, scopes)
                    credentials = flow.run_local_server(port=8080)
                    # Save credentials for future use
                    with open('token.pickle', 'wb') as token:
                        pickle.dump(credentials, token)
                except FileNotFoundError:
                    self.log_message(f"File client_secret.json non trovato. Verifica che esista nella directory corrente.")
                    messagebox.showerror("Errore", "File client_secret.json non trovato. Scaricalo dalla Google API Console.")
                    return
        
        # Create YouTube API client
        try:
            youtube = build(api_service_name, api_version, credentials=credentials)
            self.log_message("Client YouTube API creato con successo.")
        except Exception as e:
            self.log_message(f"Errore nella creazione del client YouTube API: {e}")
            messagebox.showerror("Errore", f"Errore nella creazione del client YouTube API: {e}")
            return
        
        # Prepare video metadata
        current_date = datetime.now().strftime("%d/%m/%Y")
        feed_list_text = ", ".join(self.feeds)
        video_title = f"Notiziario RSS - {current_date}"
        video_description = f"Notiziario RSS in italiano del {current_date} Feed utilizzati : {feed_list_text} "
        video_tags = ["notizie", "finanza", "economia", "mondo", "notiziario", "RSS","italiano"]
        
        # Create upload request
        request_body = {
            "snippet": {
                "title": video_title,
                "description": video_description,
                "tags": video_tags,
                "categoryId": "22"  # People & Blogs category
            },
            "status": {
                "privacyStatus": "private",  # Can be "private", "public", or "unlisted"
                "selfDeclaredMadeForKids": False
            }
        }
        
        # Show a dialog to confirm upload and set privacy status
        def show_upload_dialog():
            upload_window = tk.Toplevel(self.root)
            upload_window.title("Caricamento su YouTube")
            upload_window.geometry("400x300")
            
            ttk.Label(upload_window, text="Impostazioni di caricamento", font=("Helvetica", 12, "bold")).pack(pady=10)
            
            # Title field
            ttk.Label(upload_window, text="Titolo:").pack(anchor="w", padx=20)
            title_var = tk.StringVar(value=video_title)
            ttk.Entry(upload_window, textvariable=title_var, width=50).pack(fill="x", padx=20, pady=5)
            
            # Description field
            ttk.Label(upload_window, text="Descrizione:").pack(anchor="w", padx=20)
            desc_var = tk.StringVar(value=video_description)
            desc_entry = scrolledtext.ScrolledText(upload_window, width=48, height=5)
            desc_entry.insert("1.0", video_description)
            desc_entry.pack(fill="x", padx=20, pady=5)
            
            # Privacy status
            ttk.Label(upload_window, text="Privacy:").pack(anchor="w", padx=20)
            privacy_var = tk.StringVar(value="private")
            privacy_frame = ttk.Frame(upload_window)
            privacy_frame.pack(fill="x", padx=20)
            
            ttk.Radiobutton(privacy_frame, text="Privato", variable=privacy_var, value="private").pack(side="left", padx=5)
            ttk.Radiobutton(privacy_frame, text="Non in elenco", variable=privacy_var, value="unlisted").pack(side="left", padx=5)
            ttk.Radiobutton(privacy_frame, text="Pubblico", variable=privacy_var, value="public").pack(side="left", padx=5)
            
            def start_upload():
                nonlocal request_body
                
                # Update request with user settings
                request_body["snippet"]["title"] = title_var.get()
                request_body["snippet"]["description"] = desc_entry.get("1.0", tk.END).strip()
                request_body["status"]["privacyStatus"] = privacy_var.get()
                
                upload_window.destroy()
                
                # Perform the upload in a separate thread
                threading.Thread(target=perform_upload, daemon=True).start()
                
            def cancel_upload():
                upload_window.destroy()
                self.log_message("Caricamento annullato.")
                
            # Buttons
            buttons_frame = ttk.Frame(upload_window)
            buttons_frame.pack(fill="x", padx=20, pady=20)
            
            ttk.Button(buttons_frame, text="Carica", command=start_upload).pack(side="left", padx=5)
            ttk.Button(buttons_frame, text="Annulla", command=cancel_upload).pack(side="right", padx=5)
            
        def perform_upload():
            self.log_message(f"Inizio caricamento di {self.output_vfile} su YouTube...")
            self.status_var.set("Caricamento su YouTube in corso...")
            self.progress.start()
            
            try:
                # Upload the video
                media = MediaFileUpload(self.output_vfile, 
                                        chunksize=1024*1024, 
                                        resumable=True,
                                        mimetype="video/mp4")
                
                # Create the API request
                request = youtube.videos().insert(
                    part=",".join(request_body.keys()),
                    body=request_body,
                    media_body=media
                )
                
                # Execute the upload and track progress
                response = None
                retry = 0
                while response is None:
                    try:
                        status, response = request.next_chunk()
                        if status:
                            percent = int(status.progress() * 100)
                            self.log_message(f"Caricamento: {percent}%")
                    except Exception as e:
                        retry += 1
                        if retry > 10:
                            raise e
                        self.log_message(f"Errore durante il caricamento (tentativo {retry}/10): {e}")
                        time.sleep(2)  # Wait before retrying
                
                video_id = response["id"]
                video_url = f"https://www.youtube.com/watch?v={video_id}"
                
                self.log_message(f"Caricamento completato con successo! Video ID: {video_id}")
                self.log_message(f"URL del video: {video_url}")
                self.progress.stop()
                self.status_var.set("Caricamento completato")
                
                # Show success message
                messagebox.showinfo("Successo", f"Video caricato con successo!\n\nURL: {video_url}")
                
                # Try to open the browser with the video URL
                try:
                    import webbrowser
                    webbrowser.open(video_url)
                except:
                    pass
                    
            except Exception as e:
                self.log_message(f"Errore durante il caricamento: {e}")
                self.progress.stop()
                self.status_var.set("Errore nel caricamento")
                messagebox.showerror("Errore", f"Errore durante il caricamento su YouTube: {e}")
        
        # Show the upload dialog
        show_upload_dialog()         
    
    def call_mix_audio(self):
        self.salva_audio()
        
        # Assicurati di usare il percorso corretto con l'estensione giusta
        audio_file = self.audio_file
        if audio_file.endswith('.txt'):
            audio_file = audio_file.replace('.txt', '.mp3')
            
        self.mix_audio(audio_file, "instrumental.mp3", self.audio_file_mixed)
    def call_mix_video(self):
        with open(self.output_file, "r", encoding="utf-8") as file:
            text = file.read()
            self.mix_video(text, self.audio_file_mixed, self.output_vfile)
    def mix_video(self, text, audio_file, output_file):
        self.log_message("Avvio creazione video con sottotitoli...")

        # Verificare che il file audio esista
        if not os.path.exists(audio_file):
            raise FileNotFoundError(f"File audio non trovato: {audio_file}")

        # File intro
        intro_video = "intro.mpg"
        if not os.path.exists(intro_video):
            raise FileNotFoundError(f"Video di introduzione non trovato: {intro_video}")

        # Configurazione video
        video_size = (1920, 1080)
        fps = 30
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')

        # Creare il file video di output temporaneo
        temp_video = "temp_video.mp4"
        video_writer = cv2.VideoWriter(temp_video, fourcc, fps, video_size)

        # *** 1. Aggiungere l'intro con data ***
        self.log_message("Aggiunta dell'introduzione con data...")
        cap = cv2.VideoCapture(intro_video)
        font_path = "C:\\Windows\\Fonts\\arial.ttf"
        font_size = 80  # Aumentato per rendere la data più visibile
        font = ImageFont.truetype(font_path, font_size)

        intro_frames = []
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break  # Fine del video

            # Converti in PIL per aggiungere la data
            pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            draw = ImageDraw.Draw(pil_img)

            # Testo con data, centrato in alto
            today_date = datetime.now().strftime("%d/%m/%Y")
            bbox = draw.textbbox((0, 0), today_date, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            text_position = ((video_size[0] - text_width) // 2, 100)  # Centrato in alto
            draw.text(text_position, today_date, font=font, fill=(255, 255, 255))

            # Converti di nuovo in OpenCV
            frame_with_date = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
            video_writer.write(frame_with_date)
            intro_frames.append(frame_with_date)

        cap.release()
        self.log_message("Intro con data aggiunta.")

        # *** 2. Montaggio notizie ***
        background_images = ["1.webp", "2.webp", "3.webp", "4.webp", "5.webp"]
        
        for img in background_images:
            if not os.path.exists(img):
                self.log_message(f"Immagine {img} non trovata, creando immagine vuota.")
                blank_img = Image.new('RGB', video_size, color=(0, 0, 0))
                blank_img.save(img)

        # Ottenere la durata dell'audio
        audio = pygame.mixer.Sound(audio_file)
        audio_duration = audio.get_length() - 4  # Sottrai 4 secondi per compensare il ritardo

        # Dividere il testo in segmenti per i sottotitoli
        segments = [seg for seg in re.split(r'(?<=[.!?])\s+', text) if seg.strip()]
        
        segment_duration = audio_duration / len(segments)
        frames_per_segment = int(segment_duration * fps)

        # Caricare immagini di sfondo
        bg_images = [cv2.resize(cv2.imread(img_path) if cv2.imread(img_path) is not None else np.zeros((1080, 1920, 3), np.uint8), video_size) for img_path in background_images]

        # Font per sottotitoli
        font_size_subs = 70
        font_subs = ImageFont.truetype(font_path, font_size_subs)

        def add_scrolling_subtitles(frame, text, font, frame_count, total_frames):
            draw = ImageDraw.Draw(frame)
            clean_text = text.replace('\n', ' ').strip()
            bbox = draw.textbbox((0, 0), clean_text, font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            y_position = (video_size[1] - text_height) // 2
            total_travel_distance = video_size[0] + text_width
            completion_percentage = frame_count / total_frames
            x_position = video_size[0] - (completion_percentage * total_travel_distance)
            
            draw.text((x_position, y_position), clean_text, font=font, fill=(255, 255, 255))
            return frame

        # Generare il video con la voce narrante dopo l'intro
        self.log_message("Inizio montaggio notizie...")
        for i, segment in enumerate(segments):
            bg_idx = i % len(bg_images)
            background = bg_images[bg_idx].copy()
            pil_img = Image.fromarray(cv2.cvtColor(background, cv2.COLOR_BGR2RGB))

            for frame_count in range(frames_per_segment):
                frame_with_subtitles = add_scrolling_subtitles(pil_img.copy(), segment, font_subs, frame_count, frames_per_segment)
                frame_with_subtitles_cv = cv2.cvtColor(np.array(frame_with_subtitles), cv2.COLOR_RGB2BGR)
                video_writer.write(frame_with_subtitles_cv)

        # Rilascia il writer
        video_writer.release()

        # *** 3. Unire video e audio con ffmpeg ***
        try:
            final_output = output_file
            cmd = [
                "ffmpeg", "-y",
                "-i", temp_video,
                "-i", audio_file,
                "-c:v", "copy",
                "-c:a", "aac",
                "-strict", "experimental",
                final_output
            ]

            self.log_message("Esecuzione di ffmpeg per unire video e audio...")
            subprocess.run(cmd, check=True, stderr=subprocess.PIPE)

            os.remove(temp_video)
            self.log_message("Video con sottotitoli creato con successo!")
    
        except subprocess.CalledProcessError as e:
            self.log_message(f"Errore ffmpeg: {e.stderr.decode() if e.stderr else str(e)}")
            os.rename(temp_video, output_file)
        except FileNotFoundError:
            self.log_message("ffmpeg non trovato, salvataggio video senza audio")
            os.rename(temp_video, output_file)

    def call_mix_audio(self):
        self.salva_audio()
        self.mix_audio(self.audio_file, "instrumental.mp3", self.audio_file_mixed)

    def load_feeds(self):
        try:
            if os.path.exists(self.feeds_file):
                with open(self.feeds_file, 'r') as f:
                    return json.load(f)
            return ["https://www.ilsole24ore.com/rss/mondo.xml"]
        except Exception as e:
            self.log_message(f"Errore nel caricamento dei feed: {e}")
            return ["https://www.ilsole24ore.com/rss/mondo.xml"]

    def save_feeds(self):
        try:
            with open(self.feeds_file, 'w') as f:
                json.dump(self.feeds, f, indent=2)
        except Exception as e:
            self.log_message(f"Errore nel salvataggio dei feed: {e}")

    def update_feeds_listbox(self):
        self.feeds_listbox.delete(0, tk.END)
        for feed in self.feeds:
            self.feeds_listbox.insert(tk.END, feed)

    def add_feed(self):
        url = self.feed_entry.get().strip()
        if url:
            if url not in self.feeds:
                self.feeds.append(url)
                self.save_feeds()
                self.update_feeds_listbox()
                self.feed_entry.delete(0, tk.END)
                self.log_message(f"Feed aggiunto: {url}")
            else:
                messagebox.showwarning("Avviso", "Questo feed è già presente nella lista!")
        else:
            messagebox.showwarning("Avviso", "Inserisci un URL valido!")

    def remove_feed(self):
        selection = self.feeds_listbox.curselection()
        if selection:
            idx = selection[0]
            url = self.feeds[idx]
            del self.feeds[idx]
            self.save_feeds()
            self.update_feeds_listbox()
            self.log_message(f"Feed rimosso: {url}")
        else:
            messagebox.showwarning("Avviso", "Seleziona un feed da rimuovere!")

    def edit_feed(self):
        selection = self.feeds_listbox.curselection()
        if selection:
            idx = selection[0]
            old_url = self.feeds[idx]
            self.feed_entry.delete(0, tk.END)
            self.feed_entry.insert(0, old_url)
            
            def save_edit():
                new_url = self.feed_entry.get().strip()
                if new_url and new_url != old_url:
                    self.feeds[idx] = new_url
                    self.save_feeds()
                    self.update_feeds_listbox()
                    self.feed_entry.delete(0, tk.END)
                    edit_window.destroy()
                    self.log_message(f"Feed modificato: {old_url} -> {new_url}")
            
            edit_window = tk.Toplevel(self.root)
            edit_window.title("Modifica Feed")
            
            ttk.Label(edit_window, text="Modifica URL del feed:").pack(pady=5)
            edit_entry = ttk.Entry(edit_window, width=60)
            edit_entry.insert(0, old_url)
            edit_entry.pack(pady=5)
            
            ttk.Button(edit_window, text="Salva", command=save_edit).pack(pady=5)
        else:
            messagebox.showwarning("Avviso", "Seleziona un feed da modificare!")

    def mix_audio(self, news_audio_path, instrumental_path, output_path, instrumental_volume=0.2):
        self.log_message("Avvio del processo di mixaggio audio...")

        if not os.path.exists(news_audio_path):
            self.log_message(f"Errore: File notizie non trovato - {news_audio_path}")
            raise FileNotFoundError(f"File notizie non trovato: {news_audio_path}")

        if not os.path.exists(instrumental_path):
            self.log_message(f"Errore: File strumentale non trovato - {instrumental_path}")
            raise FileNotFoundError(f"File strumentale non trovato: {instrumental_path}")

        self.log_message("Inizializzazione del mixer di pygame...")
        pygame.mixer.init()

        self.log_message("Caricamento dei file audio...")
        news_sound = pygame.mixer.Sound(news_audio_path)
        instr_sound = pygame.mixer.Sound(instrumental_path)

        self.log_message("Convertendo gli audio in array numpy...")
        news_array = pygame.sndarray.array(news_sound).astype(np.int32)
        instr_array = pygame.sndarray.array(instr_sound).astype(np.int32)

        self.log_message("Preparazione del file strumentale alla lunghezza necessaria...")
        news_length = news_array.shape[0]
        instr_length = instr_array.shape[0]

        num_repeats = int(np.ceil(news_length / instr_length))
        instr_tiled = np.tile(instr_array, (num_repeats, 1))[:news_length]

        self.log_message("Mixando audio con volume strumentale ridotto...")
        mixed = news_array + (instrumental_volume * instr_tiled).astype(np.int32)

        self.log_message("Clipping del segnale per evitare distorsioni...")
        mixed = np.clip(mixed, -32768, 32767).astype(np.int16)

        self.log_message("Recupero dei parametri audio...")
        init_values = pygame.mixer.get_init()
        sample_rate = init_values[0] if init_values is not None else 44100
        n_channels = news_array.shape[1] if len(news_array.shape) > 1 else 1

        wav_output_path = output_path.replace(".mp3", ".wav")

        self.log_message(f"Salvataggio del file WAV temporaneo: {wav_output_path}")
        with wave.open(wav_output_path, 'wb') as wf:
            wf.setnchannels(n_channels)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(mixed.tobytes())

        self.log_message(f"File WAV: {wav_output_path}")

        self.log_message("Mixaggio audio completato con successo!")

    def test_feed(self):
        selection = self.feeds_listbox.curselection()
        if selection:
            idx = selection[0]
            url = self.feeds[idx]
            self.status_var.set("Testing feed...")
            
            def test_thread():
                try:
                    feed = feedparser.parse(url)
                    if feed.entries:
                        self.root.after(0, lambda: self.log_message(f"Feed valido: {url}"))
                        self.root.after(0, lambda: messagebox.showinfo("Successo", f"Feed valido: trovati {len(feed.entries)} articoli"))
                    else:
                        self.root.after(0, lambda: self.log_message(f"Feed non valido: {url}"))
                        self.root.after(0, lambda: messagebox.showerror("Errore", "Feed non valido o vuoto"))
                except Exception as e:
                    self.root.after(0, lambda: self.log_message(f"Errore nel test del feed: {e}"))
                    self.root.after(0, lambda: messagebox.showerror("Errore", f"Errore nel test del feed: {e}"))
                finally:
                    self.root.after(0, lambda: self.status_var.set("Pronto"))
            
            threading.Thread(target=test_thread, daemon=True).start()
        else:
            messagebox.showwarning("Avviso", "Seleziona un feed da testare!")
        
    def load_news_content(self):
        try:
            with open(self.input_file, "r", encoding="utf-8") as file:
                content = file.read()
                self.news_content.insert(tk.END, content)
        except Exception as e:
            self.log_message(f"Errore nel caricamento del contenuto: {e}")

    def play_audio(self):
        try:
            audio_file = self.audio_file
            # Controlla se il file esiste, altrimenti prova con l'estensione .mp3
            if not os.path.exists(audio_file) and audio_file.endswith('.txt'):
                audio_file = audio_file.replace('.txt', '.mp3')
                
            if not os.path.exists(audio_file):
                self.log_message(f"Errore: File audio non trovato - {audio_file}")
                return
                
            if mixer.music.get_busy():
                mixer.music.stop()
                
            mixer.music.load(audio_file)
            mixer.music.play()
            self.log_message(f"Riproduzione audio avviata da {audio_file}")
        except Exception as e:
            self.log_message(f"Errore durante la riproduzione audio: {e}")
            messagebox.showerror("Errore", f"Errore durante la riproduzione audio: {e}")

    def stop_audio(self):
        mixer.music.stop()
        mixer.music.unload()
        self.log_message("Riproduzione audio fermata")

    def play_video(self):
        """ Avvia la riproduzione video in un thread separato. """
        def run():
            try:
                cap = cv2.VideoCapture(self.output_vfile)
                if not cap.isOpened():
                    self.log_message("Errore: impossibile aprire il video")
                    return

                self.video_running = True
                cv2.namedWindow("Riproduzione Video", cv2.WINDOW_NORMAL)

                while self.video_running and cap.isOpened():
                    ret, frame = cap.read()
                    if not ret:
                        break

                    cv2.imshow("Riproduzione Video", frame)
                    if cv2.waitKey(30) & 0xFF == ord("q"):  # Chiudi con 'q'
                        break  

                cap.release()
                cv2.destroyAllWindows()
                self.log_message("Riproduzione video terminata")

            except Exception as e:
                self.log_message(f"Errore durante la riproduzione video: {e}")

        if hasattr(self, "video_thread") and self.video_thread.is_alive():
            self.stop_video()  # Ferma eventuale video in corso prima di avviarne uno nuovo

        self.video_thread = threading.Thread(target=run, daemon=True)
        self.video_thread.start()

        
    def log_message(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_area.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_area.see(tk.END)

    def pulisci_testo(self, testo):
        testo = "\n".join(line.strip() for line in testo.splitlines() if line.strip())
        return testo.strip()
    def pulisci_testo2(self, testo):
        return re.sub(r'[\*#]', '', testo)

    def ottieni_contenuto_articolo(self, url):
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, "html.parser")
                paragraphs = soup.find_all("p")
                contenuto = "\n".join(p.get_text() for p in paragraphs if p.get_text().strip())
                return self.pulisci_testo(contenuto) if contenuto else "Contenuto non disponibile"
            else:
                self.log_message(f"Errore nel recupero dell'articolo da {url}")
                return "Errore nel recupero dell'articolo"
        except Exception as e:
            self.log_message(f"Errore durante l'accesso a {url}: {e}")
            return "Errore nel recupero dell'articolo"

    def riassumi_con_ollama(self, testo, max_words):
        prompt = f"riassumi in italiano in massimo {max_words} parole, elimina solo le parti di riassunto non attinenti al titolo, senza considerare i disclaimer,i menu del sito,i link ad altre notizie, elementi non attinenti all'articolo : {testo}"
        
        url = "http://localhost:11434/api/generate"
        headers = {"Content-Type": "application/json"}
        
        payload = {
            "model": "gemma2:9b-instruct-q4_K_M",
            "prompt": prompt,
            "stream": False
        }

        try:
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            risultato = response.json().get("response", "").strip()
            risultato = self.pulisci_testo2(risultato)
            return risultato
        except requests.exceptions.RequestException as e:
            self.log_message(f"Errore durante la richiesta a Ollama: {e}")
            return "Riassunto non disponibile"

    def raccogli_notizie(self):
        max_notizie_per_feed = self.max_news_var.get()  # Ogni feed fornisce max_news_var notizie
        max_words = self.max_words_var.get()
        notizie_raccolte = []

        for feed_url in self.feeds:
            self.log_message(f"Parsing: {feed_url}")
            feed = feedparser.parse(feed_url)
            if not feed.entries:
                self.log_message(f"Errore: Nessuna notizia trovata per {feed_url}")
                continue

            count = 0
            for entry in feed.entries[:max_notizie_per_feed]:  # Scarica fino a max_news_var per feed
                title = entry.get("title", "Titolo non disponibile")
                link = entry.get("link", "Link non disponibile")
                contenuto = self.ottieni_contenuto_articolo(link)
                riassunto = self.riassumi_con_ollama(contenuto, max_words)
                riassunto = self.pulisci_testo2(riassunto)
                notizia = f"Titolo: {title}\nRiassunto:\n{riassunto}\n\n"
                notizie_raccolte.append(notizia)

                self.log_message(f"Aggiunto: {title}")
                count += 1
                if count >= max_notizie_per_feed:
                    break  # Passa al prossimo feed quando ha raccolto abbastanza notizie

        with open(self.input_file, "w", encoding="utf-8") as file:
            file.write("\n".join(notizie_raccolte))    

    def preprocess_text_for_speech(self, text):
        """
        Prepara il testo per la sintesi vocale migliorando la punteggiatura
        e inserendo pause dove necessario.
        """
        # Normalizza gli spazi e la punteggiatura
        text = re.sub(r'\s+', ' ', text)  # Rimuove spazi multipli
        text = re.sub(r'\s+([.,;:!?])', r'\1', text)  # Rimuove spazi prima della punteggiatura
        
        # Assicura pause adeguate dopo la punteggiatura
        text = re.sub(r'([.!?])\s+', r'\1 ', text)  # Aggiunge spazio dopo . ! ?
        text = re.sub(r'([,;:])\s+', r'\1 ', text)  # Aggiunge spazio dopo , ; :
        
        # Migliora la lettura dei numeri e delle abbreviazioni
        text = re.sub(r'(\d+)\.(\d+)', r'\1 virgola \2', text)  # 10.5 -> "10 virgola 5"
        text = re.sub(r'(\d{1,3})(?=(\d{3})+(?!\d))', r'\1.', text)  # 1000000 -> "1.000.000"
        text = re.sub(r'(\d+)%', r'\1 per cento', text)  # 10% -> "10 per cento"
        
        # Abbreviazioni comuni in italiano
        abbreviations = {
            'dott.': 'dottor',
            'prof.': 'professor',
            'sig.': 'signor',
            'dr.': 'dottor',
            'etc.': 'eccetera',
            'es.': 'esempio',
            'art.': 'articolo',
            'n.': 'numero',
        }
        
        for abbr, full in abbreviations.items():
            text = re.sub(r'\b' + re.escape(abbr) + r'\b', full, text)
        
        # Aggiunge pause virtuali dopo frasi lunghe e congiunzioni
        text = re.sub(r'([.!?]) ([A-Z][a-z])', r'\1  \2', text)  # Doppio spazio dopo punto seguito da maiuscola
        text = re.sub(r', (e|ma|però|quindi|infatti|tuttavia|inoltre) ', r',  \1 ', text)  # Doppio spazio dopo virgola + congiunzione
        
        # Aggiunge pause dopo virgole in frasi lunghe
        text = re.sub(r'((?:[^,.!?;:]{30,}),)', r'\1 ', text)  # Aggiunge uno spazio extra dopo virgole in frasi lunghe
        
        return text

    def divide_text_into_segments(self, text, max_chars=1000):
        """
        Divide il testo in segmenti basandosi sui segni di punteggiatura naturali
        come punti e virgole, invece che su un numero fisso di parole.
        """
        segments = []
        
        # Prima dividi il testo in frasi complete (con punti)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        current_segment = ""
        
        for sentence in sentences:
            # Se la frase è già troppo lunga, dividila in parti basate su virgole
            if len(sentence) > max_chars:
                # Dividi sulle virgole
                comma_parts = re.split(r'(?<=,)\s+', sentence)
                
                for part in comma_parts:
                    if len(current_segment) + len(part) <= max_chars:
                        current_segment += part + " "
                    else:
                        if current_segment:
                            segments.append(current_segment.strip())
                        current_segment = part + " "
            
            # Se aggiungere questa frase supera il limite, inizia un nuovo segmento
            elif len(current_segment) + len(sentence) > max_chars:
                segments.append(current_segment.strip())
                current_segment = sentence + " "
            else:
                current_segment += sentence + " "
        
        # Aggiungi l'ultimo segmento se non vuoto
        if current_segment.strip():
            segments.append(current_segment.strip())
        
        return segments

    def salva_audio(self):
        """
        Utilizza gTTS per generare un file audio con pause migliorate
        per una lettura più naturale.
        """
        try:
            with open(self.output_file, "r", encoding="utf-8") as file:
                text = file.read().strip()
                
            if not text:
                self.log_message("Errore: il testo da convertire è vuoto")
                return
                
            self.log_message("Pre-processing del testo per migliorare le pause...")
            
            # Pre-processing del testo per migliorare le pause
            processed_text = self.preprocess_text_for_speech(text)
            
            # Correggi l'estensione del file audio
            output_file = self.audio_file.replace('.txt', '.mp3')
            
            # Dividi il testo in segmenti basati sulla punteggiatura naturale
            segments = self.divide_text_into_segments(processed_text)
                
            self.log_message(f"Testo diviso in {len(segments)} segmenti basati sulla punteggiatura naturale")
            
            # File temporanei per ogni segmento
            temp_files = []
            
            # Genera l'audio per ogni segmento
            for i, segment in enumerate(segments):
                self.log_message(f"Elaborazione segmento {i+1} di {len(segments)}...")
                
                temp_file = f"temp_audio_{i}.mp3"
                tts = gTTS(text=segment, lang='it', slow=False)
                tts.save(temp_file)
                temp_files.append(temp_file)
                
                # Aggiungi una piccola pausa per evitare di raggiungere limiti API
                time.sleep(0.5)
            
            # Concatena i file audio
            import io
            from pydub import AudioSegment
            
            try:
                # Concatenazione con pydub
                self.log_message("Concatenazione file audio...")
                combined = AudioSegment.empty()
                
                for i, temp_file in enumerate(temp_files):
                    audio_segment = AudioSegment.from_mp3(temp_file)
                    
                    # Aggiungi una piccola pausa tra segmenti (tranne il primo)
                    if i > 0:
                        silence = AudioSegment.silent(duration=200)  # 200ms di pausa
                        combined += silence
                    
                    combined += audio_segment
                
                self.log_message("Regolazione della velocità dell'audio...")
                combined = combined.speedup(playback_speed=1.15)  # Velocità leggermente ridotta rispetto a prima
                
                # Esporta il file audio combinato
                combined.export(output_file, format="mp3", bitrate="192k")  # Bitrate più alto per qualità migliore
                self.log_message(f"Audio combinato salvato in {output_file}")
                
                # Aggiorna il riferimento al file audio
                self.audio_file = output_file
                
            except Exception as pydub_error:
                self.log_message(f"Errore con pydub: {pydub_error}")
                
                # Fallback: Prova con un altro metodo più semplice
                self.log_message("Tentativo con metodo alternativo...")
                try:
                    # Usa l'ultimo segmento generato come file audio
                    if temp_files:
                        import shutil
                        shutil.copy(temp_files[-1], output_file)
                        self.log_message(f"Audio parziale salvato in {output_file}")
                        self.audio_file = output_file
                except Exception as e:
                    self.log_message(f"Anche il metodo alternativo è fallito: {e}")
                    raise
            
            # Pulizia dei file temporanei
            for temp_file in temp_files:
                try:
                    os.remove(temp_file)
                except:
                    pass
                    
            if os.path.exists("file_list.txt"):
                try:
                    os.remove("file_list.txt")
                except:
                    pass
            
        except Exception as e:
            self.log_message(f"Errore durante la generazione dell'audio: {str(e)}")
            
            # Ultimo tentativo: genera un singolo file
            try:
                self.log_message("Ultimo tentativo: generazione singolo file audio...")
                output_file = self.audio_file.replace('.txt', '.mp3')
                tts = gTTS(text=text[:min(len(text), 5000)], lang='it', slow=False)
                tts.save(output_file)
                self.audio_file = output_file
                self.log_message(f"Audio base salvato in {output_file}")
            except Exception as e2:
                self.log_message(f"Tutti i tentativi sono falliti: {str(e2)}")
                raise 

    def split_long_sentence(self, sentence, max_segment_length=400):
        """
        Divide una frase lunga in segmenti più piccoli
        basandosi su punti di pausa naturali come virgole, congiunzioni, ecc.
        """
        if len(sentence) <= max_segment_length:
            return [sentence]
        
        # Punti di divisione in ordine di priorità (dal più forte al più debole)
        split_points = [
            r'(?<=,)\s+',               # Dopo le virgole
            r'\s+(?=e\s+)',             # Prima di "e"
            r'\s+(?=ma\s+)',            # Prima di "ma"
            r'\s+(?=che\s+)',           # Prima di "che"
            r'\s+(?=inoltre\s+)',       # Prima di "inoltre"
            r'\s+(?=tuttavia\s+)',      # Prima di "tuttavia"
            r'\s+(?=quindi\s+)',        # Prima di "quindi"
            r'\s+(?=perché\s+)',        # Prima di "perché"
            r'\s+(?=quando\s+)',        # Prima di "quando"
            r'\s+(?=se\s+)',            # Prima di "se"
            r'\s+(?=[A-Z][a-z]+\s+)',   # Prima di una parola che inizia con la maiuscola (possibile nome proprio)
            r'\s+(?=\w{3,}\s+)',        # Prima di qualsiasi parola con almeno 3 caratteri
        ]
        
        # Prova a dividere usando i punti di divisione in ordine
        for pattern in split_points:
            parts = re.split(pattern, sentence)
            if len(parts) > 1:
                result = []
                current_part = parts[0]
                
                for i in range(1, len(parts)):
                    # Se l'unione della parte corrente con la prossima supera la lunghezza massima
                    if len(current_part) + len(parts[i]) > max_segment_length:
                        result.append(current_part)
                        current_part = parts[i]
                    else:
                        # Unisci le parti con il separatore appropriato
                        separator = ", " if pattern == r'(?<=,)\s+' else " "
                        if pattern.startswith(r'\s+(?='):
                            word = re.search(r'(?<=\=)[a-zàèìòù]+', pattern)
                            if word:
                                separator = " " + word.group(0) + " "
                        current_part += separator + parts[i]
                
                if current_part:
                    result.append(current_part)
                
                # Se abbiamo ottenuto una buona divisione, usala
                if len(result) > 1 and all(len(p) <= max_segment_length for p in result):
                    return result
        
        # Se non siamo riusciti a trovare buoni punti di divisione, dividi forzatamente
        return [sentence[:max_segment_length], sentence[max_segment_length:]]
        
        return segments
    def start_collection(self):
        self.collect_button.state(['disabled'])
        self.status_var.set("Raccogliendo notizie...")
        self.progress.start()
        self.log_message("Avvio raccolta notizie...")
    
        def collection_thread():
            try:
                self.raccogli_notizie()
                self.root.after(0, self.collection_complete)
            except Exception as e:
                error_message = str(e)
                self.root.after(0, lambda error_message=error_message: self.collection_error(error_message))
    
        threading.Thread(target=collection_thread, daemon=True).start()
    
    def collection_complete(self):
        self.progress.stop()
        self.collect_button.state(['!disabled'])
        self.status_var.set("Raccolta notizie completata")
        self.log_message("Raccolta notizie completata con successo")
    
    def collection_error(self, error_message):
        self.progress.stop()
        self.collect_button.state(['!disabled'])
        self.status_var.set("Errore durante la raccolta")
        self.log_message(f"Errore: {error_message}")
    
    def start_analysis(self):
        self.analyze_button.state(['disabled'])
        self.status_var.set("Analizzando notizie...")
        self.progress.start()
        self.log_message("Avvio analisi notizie...")
        
        def analysis_thread():
            try:
                self.analizza_notizie_e_generare_bias()
                self.root.after(0, self.analysis_complete)
            except Exception as e:
                error_message = str(e)
                self.root.after(0, lambda error_message=error_message: self.analysis_error(error_message))
        
        threading.Thread(target=analysis_thread, daemon=True).start()
    
    def analysis_complete(self):
        self.progress.stop()
        self.analyze_button.state(['!disabled'])
        self.status_var.set("Analisi completata")
        self.log_message("Analisi completata con successo")
    
    def analysis_error(self, error_message):
        self.progress.stop()
        self.analyze_button.state(['!disabled'])
        self.status_var.set("Errore durante l'analisi")
        self.log_message(f"Errore: {error_message}")

def main():
    root = tk.Tk()
    app = ForexAnalysisGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()

