"""
Text-to-Speech handler for NPC voice synthesis
Uses gTTS with Wavenet neural voices for Italian
"""

import os
import re
import time
import tempfile
from pathlib import Path
from typing import Optional, List
from io import BytesIO
import logging
from gtts import gTTS
import pygame

logger = logging.getLogger(__name__)

class TTSHandler:
    """Handles text-to-speech conversion for NPC responses"""
    
    def __init__(self, cache_dir: Optional[str] = None):
        """
        Initialize TTS handler
        
        Args:
            cache_dir: Directory for caching audio files
        """
        self.cache_dir = Path(cache_dir) if cache_dir else Path(tempfile.gettempdir()) / "npc_tts_cache"
        self.cache_dir.mkdir(exist_ok=True)
        
        # Initialize pygame mixer for audio playback
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        logger.info("TTS Handler initialized with gTTS + Wavenet voices")
        
    def preprocess_text_for_speech(self, text: str) -> str:
        """
        Prepara il testo italiano per la sintesi vocale
        
        Args:
            text: Testo da preprocessare
            
        Returns:
            Testo ottimizzato per TTS
        """
        # Rimuovi virgolette dal testo parlato
        text = re.sub(r'["""\'\'`„"‚'']', '', text)
        
        # Normalizza spazi e punteggiatura
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\s+([.,;:!?])', r'\1', text)
        
        # Aggiungi pause dopo punteggiatura
        text = re.sub(r'([.!?])\s+', r'\1  ', text)
        text = re.sub(r'([,;:])\s+', r'\1 ', text)
        
        # Converti numeri in formato parlato
        text = re.sub(r'(\d+)\.(\d+)', r'\1 virgola \2', text)
        text = re.sub(r'(\d+)%', r'\1 per cento', text)
        
        # Espandi abbreviazioni comuni italiane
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
            text = re.sub(r'\b' + re.escape(abbr) + r'\b', full, text, flags=re.IGNORECASE)
        
        # Aggiungi pause virtuali per frasi lunghe
        text = re.sub(r'([.!?]) ([A-Z][a-z])', r'\1  \2', text)
        text = re.sub(r', (e|ma|però|quindi|infatti|tuttavia|inoltre) ', r',  \1 ', text)
        
        return text
    
    def divide_text_into_segments(self, text: str, max_chars: int = 1000) -> List[str]:
        """
        Divide il testo in segmenti per sintesi ottimale
        
        Args:
            text: Testo da dividere
            max_chars: Lunghezza massima per segmento
            
        Returns:
            Lista di segmenti di testo
        """
        segments = []
        
        # Dividi prima per frasi complete
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        current_segment = ""
        
        for sentence in sentences:
            # Se la frase è troppo lunga, dividila su virgole
            if len(sentence) > max_chars:
                comma_parts = re.split(r'(?<=,)\s+', sentence)
                
                for part in comma_parts:
                    if len(current_segment) + len(part) <= max_chars:
                        current_segment += part + " "
                    else:
                        if current_segment:
                            segments.append(current_segment.strip())
                        current_segment = part + " "
            
            elif len(current_segment) + len(sentence) > max_chars:
                segments.append(current_segment.strip())
                current_segment = sentence + " "
            else:
                current_segment += sentence + " "
        
        # Aggiungi l'ultimo segmento
        if current_segment.strip():
            segments.append(current_segment.strip())
        
        return segments
    
    def text_to_speech(
        self, 
        text: str, 
        npc_name: str,
        speed: float = 1.15,
        cache: bool = True
    ) -> bytes:
        """
        Converte testo in audio MP3
        
        Args:
            text: Testo da convertire
            npc_name: Nome NPC per cache
            speed: Velocità del parlato (1.0 = normale)
            cache: Se True, usa cache per risposte ripetute
            
        Returns:
            Bytes dell'audio MP3
        """
        try:
            # Genera hash univoco per cache
            import hashlib
            text_hash = hashlib.md5(f"{npc_name}:{text}".encode()).hexdigest()
            cache_file = self.cache_dir / f"{text_hash}.mp3"
            
            # Controlla cache
            if cache and cache_file.exists():
                logger.info(f"Audio trovato in cache per {npc_name}")
                with open(cache_file, 'rb') as f:
                    return f.read()
            
            logger.info(f"Generazione audio per {npc_name} usando gTTS italiana...")
            
            # Preprocessa il testo
            processed_text = self.preprocess_text_for_speech(text)
            
            # Genera con gTTS voce italiana standard
            audio_data = self._generate_gtts_standard(processed_text, text_hash)
            
            # Salva in cache se richiesto
            if cache and audio_data:
                with open(cache_file, 'wb') as f:
                    f.write(audio_data)
                logger.info(f"Audio salvato in cache: {cache_file}")
            
            return audio_data
            
        except Exception as e:
            logger.error(f"Errore nella generazione TTS: {e}")
            # Fallback: usa gTTS semplice con voce base
            try:
                logger.warning("Uso fallback TTS semplice")
                tts = gTTS(text=text[:500], lang='it', tld='it', slow=False)
                buffer = BytesIO()
                tts.write_to_fp(buffer)
                buffer.seek(0)
                return buffer.read()
            except Exception as e2:
                logger.error(f"Anche il fallback TTS è fallito: {e2}")
                raise
    
    def play_audio(self, audio_data: bytes) -> None:
        """
        Riproduce audio usando pygame
        
        Args:
            audio_data: Bytes dell'audio da riprodurre
        """
        try:
            # Crea file temporaneo per pygame
            temp_file = self.cache_dir / f"play_{time.time()}.mp3"
            with open(temp_file, 'wb') as f:
                f.write(audio_data)
            
            # Carica e riproduci
            pygame.mixer.music.load(str(temp_file))
            pygame.mixer.music.play()
            
            # Attendi fine riproduzione
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
            
            # Pulisci file temporaneo
            if temp_file.exists():
                temp_file.unlink()
                
        except Exception as e:
            logger.error(f"Errore nella riproduzione audio: {e}")
            raise
    
    def clear_cache(self, npc_name: Optional[str] = None) -> int:
        """
        Pulisce la cache audio
        
        Args:
            npc_name: Se specificato, pulisce solo cache per questo NPC
            
        Returns:
            Numero di file eliminati
        """
        deleted = 0
        
        try:
            if npc_name:
                # Pulisci solo file per NPC specifico
                pattern = f"*{npc_name}*.mp3"
            else:
                # Pulisci tutti i file MP3
                pattern = "*.mp3"
            
            for cache_file in self.cache_dir.glob(pattern):
                cache_file.unlink()
                deleted += 1
            
            logger.info(f"Cache TTS pulita: {deleted} file eliminati")
            
        except Exception as e:
            logger.error(f"Errore nella pulizia cache: {e}")
        
        return deleted
    
    def get_cache_size(self) -> int:
        """
        Ottiene dimensione totale della cache in bytes
        
        Returns:
            Dimensione cache in bytes
        """
        total_size = 0
        
        try:
            for cache_file in self.cache_dir.glob("*.mp3"):
                total_size += cache_file.stat().st_size
        except Exception as e:
            logger.error(f"Errore nel calcolo dimensione cache: {e}")
        
        return total_size
    
    def _generate_gtts_standard(self, text: str, text_hash: str) -> bytes:
        """
        Genera audio usando gTTS con voce italiana standard
        
        Args:
            text: Testo da sintetizzare
            text_hash: Hash per file temporanei
            
        Returns:
            Bytes dell'audio MP3
        """
        try:
            logger.info("Generazione audio con gTTS voce italiana standard")
            
            # Dividi in segmenti se necessario
            segments = self.divide_text_into_segments(text)
            
            temp_files = []
            for i, segment in enumerate(segments):
                logger.debug(f"Elaborazione segmento {i+1}/{len(segments)}")
                
                # Crea TTS con voce italiana standard
                tts = gTTS(
                    text=segment, 
                    lang='it',
                    slow=False
                )
                
                temp_file = self.cache_dir / f"gtts_temp_{text_hash}_{i}.mp3"
                tts.save(str(temp_file))
                temp_files.append(temp_file)
                
                # Pausa per evitare rate limiting
                if i < len(segments) - 1:
                    time.sleep(0.2)
            
            # Se un solo segmento, usa direttamente
            if len(temp_files) == 1:
                with open(temp_files[0], 'rb') as f:
                    audio_data = f.read()
                final_audio = temp_files[0]
            else:
                # Combina più segmenti
                try:
                    from pydub import AudioSegment
                    combined = AudioSegment.empty()
                    
                    for i, temp_file in enumerate(temp_files):
                        segment_audio = AudioSegment.from_mp3(str(temp_file))
                        if i > 0:
                            combined += AudioSegment.silent(duration=200)  # Pausa 200ms
                        combined += segment_audio
                    
                    # Salva combinato
                    final_audio = self.cache_dir / f"gtts_combined_{text_hash}.mp3"
                    combined.export(str(final_audio), format="mp3", bitrate="128k")
                    
                    with open(final_audio, 'rb') as f:
                        audio_data = f.read()
                        
                except ImportError:
                    logger.warning("pydub non disponibile, uso solo primo segmento")
                    with open(temp_files[0], 'rb') as f:
                        audio_data = f.read()
                    final_audio = temp_files[0]
            
            # Pulisci file temporanei
            for temp_file in temp_files:
                if temp_file.exists() and temp_file != final_audio:
                    temp_file.unlink()
            
            if final_audio.exists() and len(temp_files) > 1:
                final_audio.unlink()
            
            return audio_data
            
        except Exception as e:
            logger.error(f"Errore generazione gTTS: {e}")
            raise
    
