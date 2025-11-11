import os
import io
import base64
import asyncio
import tempfile
from groq import Groq
import edge_tts
from pydub import AudioSegment
from dotenv import load_dotenv, set_key

class AudioServices:
    def __init__(self):
        self.groq_client = None
        load_dotenv()
        
    def set_groq_key(self, api_key):
        """Define a chave da API Groq"""
        if api_key:
            self.groq_client = Groq(api_key=api_key)
            return True
        return False
    
    def save_key_to_env(self, api_key):
        """Salva a chave no arquivo .env"""
        env_path = ".env"
        set_key(env_path, "GROQ_API_KEY", api_key)
        return True
    
    def transcribe_audio(self, audio_file_path):
        """Transcreve áudio usando Groq API"""
        if not self.groq_client:
            return {"text": "", "log": "[ERROR] Chave da API Groq não configurada."}
        
        log_lines = []
        log_lines.append("[INFO] Iniciando requisição para Groq API...")
        log_lines.append("- Endpoint: https://api.groq.com/openai/v1/audio/transcriptions")
        log_lines.append("- Método: POST")
        log_lines.append("- Cabeçalhos:")
        log_lines.append("  - Authorization: Bearer gsk_... (Chave Ocultada)")
        log_lines.append("  - Content-Type: multipart/form-data")
        log_lines.append("- Corpo (Payload):")
        log_lines.append(f"  - file: <{os.path.basename(audio_file_path)}>")
        log_lines.append("  - model: whisper-large-v3")
        log_lines.append("  - response_format: verbose_json")
        log_lines.append("  - language: pt")
        
        try:
            import time
            start_time = time.time()
            
            with open(audio_file_path, "rb") as file:
                transcription = self.groq_client.audio.transcriptions.create(
                    file=(audio_file_path, file.read()),
                    model="whisper-large-v3",
                    response_format="verbose_json",
                    language="pt"
                )
            
            end_time = time.time()
            duration = int((end_time - start_time) * 1000)
            
            log_lines.append(f"[SUCCESS] Resposta recebida em {duration}ms.")
            log_lines.append("[INFO] Texto extraído com sucesso.")
            
            return {
                "text": transcription.text,
                "log": "\n".join(log_lines)
            }
            
        except Exception as e:
            log_lines.append(f"[ERROR] Falha na requisição: {str(e)}")
            return {
                "text": "",
                "log": "\n".join(log_lines)
            }
    
    def get_available_voices(self):
        """Retorna lista de vozes pt-BR disponíveis"""
        return {
            "Francisca (Feminina)": "pt-BR-FranciscaNeural",
            "Antonio (Masculina)": "pt-BR-AntonioNeural",
            "Brenda (Feminina)": "pt-BR-BrendaNeural",
            "Donato (Masculina)": "pt-BR-DonatoNeural",
            "Elza (Feminina)": "pt-BR-ElzaNeural",
            "Fabio (Masculina)": "pt-BR-FabioNeural",
            "Giovanna (Feminina)": "pt-BR-GiovannaNeural",
            "Humberto (Masculina)": "pt-BR-HumbertoNeural",
            "Julio (Masculina)": "pt-BR-JulioNeural",
            "Leila (Feminina)": "pt-BR-LeilaNeural",
            "Leticia (Feminina)": "pt-BR-LeticiaNeural",
            "Manuela (Feminina)": "pt-BR-ManuelaNeural",
            "Nicolas (Masculina)": "pt-BR-NicolasNeural",
            "Valeria (Feminina)": "pt-BR-ValeriaNeural",
            "Yara (Feminina)": "pt-BR-YaraNeural"
        }
    
    def synthesize_text(self, text, voice="pt-BR-FranciscaNeural", status_callback=None):
        """Sintetiza texto em áudio usando Edge TTS"""
        if not text.strip():
            return None
            
        # Segmenta o texto em chunks de até 1000 caracteres
        chunks = self._split_text(text, 1000)
        temp_files = []
        
        try:
            for i, chunk in enumerate(chunks):
                if status_callback:
                    status_callback(f"Status: Sintetizando segmento {i+1} de {len(chunks)}...")
                
                temp_file = f"_temp_{i+1:02d}.mp3"
                temp_files.append(temp_file)
                
                # Executa síntese assíncrona
                asyncio.run(self._synthesize_chunk(chunk, temp_file, voice))
            
            # Une todos os arquivos temporários
            if status_callback:
                status_callback("Status: Unindo segmentos de áudio...")
            
            combined_audio = AudioSegment.empty()
            for temp_file in temp_files:
                if os.path.exists(temp_file):
                    segment = AudioSegment.from_mp3(temp_file)
                    combined_audio += segment
            
            # Adiciona padding de silêncio (300ms no início e fim)
            silence = AudioSegment.silent(duration=300)
            combined_audio = silence + combined_audio + silence
            
            # Converte para bytes
            buffer = io.BytesIO()
            combined_audio.export(buffer, format="mp3")
            audio_bytes = buffer.getvalue()
            
            # Limpa arquivos temporários
            for temp_file in temp_files:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            
            return audio_bytes
            
        except Exception as e:
            # Limpa arquivos temporários em caso de erro
            for temp_file in temp_files:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            raise e
    
    async def _synthesize_chunk(self, text, output_file, voice):
        """Sintetiza um chunk de texto"""
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_file)
    
    def play_audio_bytes(self, audio_bytes):
        """Reproduz áudio a partir de bytes"""
        import pygame
        import tempfile
        
        # Salva temporariamente para reprodução
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_file:
            temp_file.write(audio_bytes)
            temp_path = temp_file.name
        
        try:
            pygame.mixer.init()
            pygame.mixer.music.load(temp_path)
            pygame.mixer.music.play()
            
            # Aguarda término da reprodução
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
                
        finally:
            pygame.mixer.quit()
            os.unlink(temp_path)
    
    def _split_text(self, text, max_length):
        """Divide texto em chunks menores"""
        if len(text) <= max_length:
            return [text]
        
        chunks = []
        lines = text.split('\n')
        current_chunk = ""
        
        for line in lines:
            if len(current_chunk) + len(line) + 1 <= max_length:
                current_chunk += line + '\n'
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = line + '\n'
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def save_bytes_to_file(self, audio_bytes, file_path):
        """Salva bytes de áudio em arquivo"""
        with open(file_path, 'wb') as f:
            f.write(audio_bytes)
        return True
    
    def get_base64_from_bytes(self, audio_bytes):
        """Converte bytes de áudio para Base64"""
        b64_string = base64.b64encode(audio_bytes).decode('utf-8')
        return f"data:audio/mpeg;base64,{b64_string}"