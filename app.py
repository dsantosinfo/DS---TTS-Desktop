import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import threading
import queue
import os
import pyaudio
import wave
import pyperclip
from services import AudioServices
from dotenv import load_dotenv

class AudioApp:
    def __init__(self, root):
        self.root = root
        self.root.title("DS - TTS Desktop")
        self.root.geometry("900x650")
        self.root.minsize(700, 500)
        
        # Ícone da aplicação
        try:
            self.root.iconbitmap("ico.ico")
        except:
            pass  # Ignora se o ícone não existir
        
        # Serviços
        self.services = AudioServices()
        
        # Variáveis de estado
        self.is_recording = False
        self.audio_frames = []
        self.last_audio_bytes = None
        
        # Queue para comunicação entre threads
        self.ui_queue = queue.Queue()
        
        # Configuração de áudio
        self.audio_format = pyaudio.paInt16
        self.channels = 1
        self.rate = 44100
        self.chunk = 1024
        self.audio = pyaudio.PyAudio()
        
        self.setup_ui()
        self.load_api_key()
        
        # Inicia o processamento da queue
        self.process_queue()
    
    def setup_ui(self):
        """Configura a interface do usuário"""
        # Notebook para as abas
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Aba 1: Guia
        self.setup_guide_tab(notebook)
        
        # Aba 2: Transcrição
        self.setup_transcription_tab(notebook)
        
        # Aba 3: Síntese
        self.setup_synthesis_tab(notebook)
        
        # Aba 4: Configurações
        self.setup_config_tab(notebook)
    
    def setup_transcription_tab(self, notebook):
        """Configura a aba de transcrição"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="🎙️ Transcrição")
        
        # Botões de controle
        control_frame = ttk.Frame(frame)
        control_frame.pack(fill='x', pady=5)
        
        self.record_btn = ttk.Button(control_frame, text="Gravar", command=self.toggle_recording)
        self.record_btn.pack(side='left', padx=5)
        
        self.transcribe_btn = ttk.Button(control_frame, text="Transcrever Áudio", 
                                       command=self.transcribe_audio, state='disabled')
        self.transcribe_btn.pack(side='left', padx=5)
        
        # Status
        self.transcription_status = ttk.Label(frame, text="Status: Ocioso")
        self.transcription_status.pack(anchor='w', pady=5)
        
        # Resultado
        result_frame = ttk.LabelFrame(frame, text="Resultado da Transcrição", padding=5)
        result_frame.pack(fill='both', expand=True, pady=5)
        
        self.transcription_result = scrolledtext.ScrolledText(result_frame, height=12, font=('Segoe UI', 10))
        self.transcription_result.pack(fill='both', expand=True)
        
        # Log
        log_frame = ttk.LabelFrame(frame, text="Log da Requisição", padding=5)
        log_frame.pack(fill='both', expand=True, pady=5)
        
        self.transcription_log = scrolledtext.ScrolledText(log_frame, height=6, state='disabled', font=('Consolas', 9))
        self.transcription_log.pack(fill='both', expand=True)
    
    def setup_synthesis_tab(self, notebook):
        """Configura a aba de síntese"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="🔡 Texto para Áudio")
        
        # Entrada de texto
        input_frame = ttk.LabelFrame(frame, text="Texto para Sintetizar", padding=5)
        input_frame.pack(fill='both', expand=True, pady=5)
        
        self.synthesis_input = scrolledtext.ScrolledText(input_frame, height=8, font=('Segoe UI', 10))
        self.synthesis_input.pack(fill='both', expand=True)
        
        # Seletor de voz
        voice_frame = ttk.Frame(frame)
        voice_frame.pack(fill='x', pady=5)
        
        ttk.Label(voice_frame, text="Voz:").pack(side='left', padx=5)
        self.voice_var = tk.StringVar()
        self.voice_combo = ttk.Combobox(voice_frame, textvariable=self.voice_var, state='readonly', width=25)
        
        # Carrega vozes disponíveis
        voices = self.services.get_available_voices()
        self.voice_combo['values'] = list(voices.keys())
        self.voice_combo.set("Francisca (Feminina)")  # Padrão
        self.voice_combo.pack(side='left', padx=5)
        
        # Botão de síntese
        self.synthesize_btn = ttk.Button(voice_frame, text="Sintetizar Áudio", command=self.synthesize_text)
        self.synthesize_btn.pack(side='right', padx=5)
        
        # Status
        self.synthesis_status = ttk.Label(frame, text="Status: Ocioso")
        self.synthesis_status.pack(anchor='w', pady=5)
        
        # Botões de saída
        output_frame = ttk.Frame(frame)
        output_frame.pack(fill='x', pady=5)
        
        self.play_btn = ttk.Button(output_frame, text="▶ Reproduzir", 
                                 command=self.play_audio, state='disabled')
        self.play_btn.pack(side='left', padx=5)
        
        self.save_btn = ttk.Button(output_frame, text="Salvar Áudio .mp3...", 
                                 command=self.save_audio, state='disabled')
        self.save_btn.pack(side='left', padx=5)
        
        self.copy_btn = ttk.Button(output_frame, text="Copiar Áudio (Base64)", 
                                 command=self.copy_audio_base64, state='disabled')
        self.copy_btn.pack(side='left', padx=5)
    
    def setup_config_tab(self, notebook):
        """Configura a aba de configurações"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="⚙️ Configurações")
        
        # Configuração da API Key
        config_frame = ttk.LabelFrame(frame, text="Configuração da API Groq", padding=10)
        config_frame.pack(fill='x', pady=10, padx=10)
        
        ttk.Label(config_frame, text="Chave da API (GROQ_API_KEY):").pack(anchor='w', pady=(0,5))
        
        key_frame = ttk.Frame(config_frame)
        key_frame.pack(fill='x', pady=5)
        
        self.api_key_entry = ttk.Entry(key_frame, show="*", font=('Consolas', 10))
        self.api_key_entry.pack(side='left', fill='x', expand=True, padx=(0,5))
        
        self.save_key_btn = ttk.Button(key_frame, text="Salvar Chave", command=self.save_api_key)
        self.save_key_btn.pack(side='right')
        
        self.config_status = ttk.Label(config_frame, text="Status: Carregue sua chave da Groq.", foreground='blue')
        self.config_status.pack(anchor='w', pady=(10,0))
    
    def setup_guide_tab(self, notebook):
        """Configura a aba de guia"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="📖 Guia")
        
        # Scroll para o conteúdo
        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Conteúdo do guia
        guide_text = """📖 GUIA DE USO - DS TTS Desktop

⚙️ PRIMEIRO PASSO: CONFIGURAÇÃO

1. Vá para a aba "Configurações"
2. Obtenha sua chave gratuita em: https://console.groq.com/
3. Cole a chave no campo "Chave da API"
4. Clique em "Salvar Chave"
5. Aguarde a confirmação "Chave salva e aplicada com sucesso!"

🎙️ TRANSCRIÇÃO (FALA → TEXTO)

1. Vá para a aba "Transcrição"
2. Clique no botão "Gravar"
3. Fale claramente no microfone
4. Clique em "Parar" quando terminar
5. Clique em "Transcrever Áudio"
6. Aguarde o processamento
7. O texto aparecerá na caixa "Resultado"
8. Você pode editar o texto diretamente na caixa

🔡 SÍNTESE DE FALA (TEXTO → ÁUDIO)

1. Vá para a aba "Texto para Áudio"
2. Digite ou cole o texto na caixa
3. Escolha uma voz no seletor (15 opções brasileiras)
4. Clique em "Sintetizar Áudio"
5. Aguarde o processamento (textos longos são divididos automaticamente)
6. Clique em "▶ Reproduzir" para testar o áudio
7. Escolha uma opção:
   • "Salvar Áudio .mp3..." - Salva arquivo no computador
   • "Copiar Áudio (Base64)" - Copia para área de transferência

💡 DICAS IMPORTANTES

• Para melhor transcrição: fale devagar e claramente
• Textos longos são processados em segmentos automaticamente
• O áudio tem padding de silêncio para evitar cortes
• Todas as operações funcionam offline, exceto a transcrição
• Sua chave API é salva localmente no arquivo .env

❓ SOLUÇÃO DE PROBLEMAS

• "Erro na transcrição": Verifique sua chave API e conexão
• "Microfone não funciona": Verifique permissões do Windows
• "Áudio cortado": Use textos mais longos ou aguarde o padding
• "Erro na síntese": Verifique se o texto não está vazio

👨‍💻 DESENVOLVEDOR

DSantos - Desenvolvedor Full Stack
📧 contato@dsantosinfo.com.br
🌐 github.com/dsantosinfo

Versão: 1.0.0 | 2025-11-11"""
        
        # Label com o texto do guia
        guide_label = ttk.Label(scrollable_frame, text=guide_text, 
                               font=('Segoe UI', 10), justify='left',
                               wraplength=800)
        guide_label.pack(padx=20, pady=20, anchor='nw')
        
        # Configura scroll
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
    
    def load_api_key(self):
        """Carrega a chave da API do arquivo .env"""
        load_dotenv()
        api_key = os.getenv("GROQ_API_KEY")
        if api_key:
            self.api_key_entry.insert(0, api_key)
            self.services.set_groq_key(api_key)
            self.config_status.config(text="Status: Chave carregada do .env")
    
    def save_api_key(self):
        """Salva a chave da API"""
        api_key = self.api_key_entry.get().strip()
        if not api_key:
            messagebox.showerror("Erro", "Por favor, insira uma chave válida.")
            return
        
        self.config_status.config(text="Status: Salvando...")
        
        try:
            self.services.save_key_to_env(api_key)
            self.services.set_groq_key(api_key)
            self.config_status.config(text="Status: Chave salva e aplicada com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar chave: {str(e)}")
            self.config_status.config(text="Status: Erro ao salvar chave.")
    
    def toggle_recording(self):
        """Alterna entre gravar e parar"""
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()
    
    def start_recording(self):
        """Inicia a gravação"""
        self.is_recording = True
        self.record_btn.config(text="Parar")
        self.transcribe_btn.config(state='disabled')
        self.transcription_status.config(text="Status: Gravando...")
        
        self.audio_frames = []
        
        # Inicia thread de gravação
        threading.Thread(target=self._record_audio, daemon=True).start()
    
    def stop_recording(self):
        """Para a gravação"""
        self.is_recording = False
        self.record_btn.config(text="Gravar")
        self.transcribe_btn.config(state='normal')
        self.transcription_status.config(text="Status: Gravação concluída. Pronto para transcrever.")
    
    def _record_audio(self):
        """Thread de gravação de áudio"""
        stream = self.audio.open(format=self.audio_format,
                                channels=self.channels,
                                rate=self.rate,
                                input=True,
                                frames_per_buffer=self.chunk)
        
        while self.is_recording:
            data = stream.read(self.chunk)
            self.audio_frames.append(data)
        
        stream.stop_stream()
        stream.close()
        
        # Salva o arquivo temporário
        with wave.open("temp_recording.wav", 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(self.audio.get_sample_size(self.audio_format))
            wf.setframerate(self.rate)
            wf.writeframes(b''.join(self.audio_frames))
    
    def transcribe_audio(self):
        """Transcreve o áudio gravado"""
        if not os.path.exists("temp_recording.wav"):
            messagebox.showerror("Erro", "Nenhum áudio gravado encontrado.")
            return
        
        self.record_btn.config(state='disabled')
        self.transcribe_btn.config(state='disabled')
        self.transcription_status.config(text="Status: Enviando para Groq API...")
        
        # Inicia thread de transcrição
        threading.Thread(target=self._transcribe_audio_thread, daemon=True).start()
    
    def _transcribe_audio_thread(self):
        """Thread de transcrição"""
        try:
            result = self.services.transcribe_audio("temp_recording.wav")
            self.ui_queue.put(('transcription_complete', result))
        except Exception as e:
            self.ui_queue.put(('transcription_error', str(e)))
    
    def synthesize_text(self):
        """Sintetiza texto em áudio"""
        text = self.synthesis_input.get("1.0", tk.END).strip()
        if not text:
            messagebox.showerror("Erro", "Por favor, insira algum texto para sintetizar.")
            return
        
        # Obtém voz selecionada
        voices = self.services.get_available_voices()
        selected_voice = voices[self.voice_var.get()]
        
        self.synthesize_btn.config(state='disabled')
        self.play_btn.config(state='disabled')
        self.save_btn.config(state='disabled')
        self.copy_btn.config(state='disabled')
        self.synthesis_status.config(text="Status: Iniciando síntese...")
        
        # Inicia thread de síntese
        threading.Thread(target=self._synthesize_text_thread, args=(text, selected_voice), daemon=True).start()
    
    def _synthesize_text_thread(self, text, voice):
        """Thread de síntese"""
        try:
            def status_callback(status):
                self.ui_queue.put(('synthesis_status', status))
            
            audio_bytes = self.services.synthesize_text(text, voice, status_callback)
            self.ui_queue.put(('synthesis_complete', audio_bytes))
        except Exception as e:
            self.ui_queue.put(('synthesis_error', str(e)))
    
    def play_audio(self):
        """Reproduz o áudio sintetizado"""
        if not self.last_audio_bytes:
            return
        
        self.play_btn.config(state='disabled')
        self.synthesis_status.config(text="Status: Reproduzindo...")
        
        # Inicia thread de reprodução
        threading.Thread(target=self._play_audio_thread, daemon=True).start()
    
    def _play_audio_thread(self):
        """Thread de reprodução"""
        try:
            self.services.play_audio_bytes(self.last_audio_bytes)
            self.ui_queue.put(('playback_complete', None))
        except Exception as e:
            self.ui_queue.put(('playback_error', str(e)))
    
    def save_audio(self):
        """Salva o áudio sintetizado"""
        if not self.last_audio_bytes:
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".mp3",
            filetypes=[("MP3 files", "*.mp3"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                self.services.save_bytes_to_file(self.last_audio_bytes, file_path)
                self.synthesis_status.config(text=f"Status: Áudio salvo em {file_path}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar arquivo: {str(e)}")
    
    def copy_audio_base64(self):
        """Copia áudio como Base64 para área de transferência"""
        if not self.last_audio_bytes:
            return
        
        try:
            base64_string = self.services.get_base64_from_bytes(self.last_audio_bytes)
            pyperclip.copy(base64_string)
            self.synthesis_status.config(text="Status: Áudio (Base64) copiado para a área de transferência!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao copiar para área de transferência: {str(e)}")
    
    def process_queue(self):
        """Processa mensagens da queue para atualizar UI"""
        try:
            while True:
                message_type, data = self.ui_queue.get_nowait()
                
                if message_type == 'transcription_complete':
                    self.transcription_result.delete("1.0", tk.END)
                    self.transcription_result.insert("1.0", data['text'])
                    
                    self.transcription_log.config(state='normal')
                    self.transcription_log.delete("1.0", tk.END)
                    self.transcription_log.insert("1.0", data['log'])
                    self.transcription_log.config(state='disabled')
                    
                    self.transcription_status.config(text="Status: Transcrição concluída!")
                    self.record_btn.config(state='normal')
                    self.transcribe_btn.config(state='normal')
                
                elif message_type == 'transcription_error':
                    messagebox.showerror("Erro", f"Erro na transcrição: {data}")
                    self.transcription_status.config(text="Status: Erro na transcrição.")
                    self.record_btn.config(state='normal')
                    self.transcribe_btn.config(state='normal')
                
                elif message_type == 'synthesis_status':
                    self.synthesis_status.config(text=data)
                
                elif message_type == 'synthesis_complete':
                    self.last_audio_bytes = data
                    self.synthesis_status.config(text="Status: Áudio pronto! Escolha uma opção de saída.")
                    self.synthesize_btn.config(state='normal')
                    self.play_btn.config(state='normal')
                    self.save_btn.config(state='normal')
                    self.copy_btn.config(state='normal')
                
                elif message_type == 'synthesis_error':
                    messagebox.showerror("Erro", f"Erro na síntese: {data}")
                    self.synthesis_status.config(text="Status: Erro na síntese.")
                    self.synthesize_btn.config(state='normal')
                
                elif message_type == 'playback_complete':
                    self.synthesis_status.config(text="Status: Reprodução concluída.")
                    self.play_btn.config(state='normal')
                
                elif message_type == 'playback_error':
                    messagebox.showerror("Erro", f"Erro na reprodução: {data}")
                    self.synthesis_status.config(text="Status: Erro na reprodução.")
                    self.play_btn.config(state='normal')
                
        except queue.Empty:
            pass
        
        # Reagenda para próxima verificação
        self.root.after(100, self.process_queue)
    
    def __del__(self):
        """Cleanup ao fechar aplicação"""
        if hasattr(self, 'audio'):
            self.audio.terminate()

def main():
    root = tk.Tk()
    app = AudioApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()