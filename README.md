# DS - TTS Desktop

![DS - TTS Desktop](ico.ico)

Uma ferramenta utilitária para Windows construída em Tkinter para processamento de áudio, oferecendo transcrição rápida e síntese de fala avançada.

## 🚀 Funcionalidades

### 🎙️ Transcrição Rápida
- Grave áudio do microfone com um clique
- Transcrição automática usando Groq API (modelo Whisper)
- Log detalhado das requisições
- Interface responsiva com threads separadas

### 🔡 Síntese de Fala (TTS) Avançada
- Converte textos longos em áudio MP3
- **15 vozes brasileiras** (masculinas e femininas)
- **Reprodução prévia** do áudio antes de salvar
- Segmentação automática para textos grandes
- Padding de silêncio para evitar cortes
- Opções de saída: arquivo MP3 ou Base64

### ⚙️ Configurações
- Gerenciamento seguro da chave API Groq
- Persistência em arquivo .env
- Interface mascarada para entrada de chaves

## 📦 Instalação

### Executável (Recomendado)
1. Baixe o arquivo `DS-TTS-Desktop.exe` da seção Releases
2. Execute diretamente - não precisa instalar Python

### Código Fonte
1. Clone ou baixe o projeto
2. Instale as dependências:
```bash
pip install -r requirements.txt
```
3. Execute a aplicação:
```bash
python app.py
```

## ⚙️ Configuração

1. Na aba "Configurações", insira sua chave da API Groq
2. Clique em "Salvar Chave" para persistir a configuração
3. A chave será salva no arquivo `.env` para uso futuro

## 📖 Como Usar

### Transcrição
1. Vá para a aba "🎙️ Transcrição"
2. Clique em "Gravar" para iniciar a gravação
3. Clique em "Parar" quando terminar
4. Clique em "Transcrever Áudio" para enviar para a API
5. O texto aparecerá na caixa de resultado

### Síntese de Fala
1. Vá para a aba "🔡 Texto para Áudio"
2. Cole ou digite o texto desejado
3. Escolha uma voz no seletor
4. Clique em "Sintetizar Áudio"
5. Use "▶ Reproduzir" para testar
6. Use "Salvar Áudio .mp3..." ou "Copiar Áudio (Base64)"

## 🔧 Requisitos

- Windows (testado no Windows 10/11)
- Python 3.8+ (apenas para código fonte)
- Chave da API Groq ([Obter aqui](https://console.groq.com/))
- Microfone para gravação

## 📚 Dependências

- tkinter (interface gráfica)
- pyaudio (gravação de áudio)
- groq (API de transcrição)
- edge-tts (síntese de fala)
- pydub (processamento de áudio)
- python-dotenv (gerenciamento de configurações)
- pyperclip (área de transferência)
- pygame (reprodução de áudio)

## 🏗️ Arquitetura

O projeto usa uma arquitetura baseada em threads para manter a UI responsiva:

- **app.py**: Interface principal Tkinter
- **services.py**: Lógica de backend e APIs
- **requirements.txt**: Dependências do projeto
- **build.py**: Script de build para executável

Todas as operações de I/O (gravação, API calls, processamento) são executadas em threads separadas, comunicando-se com a UI principal através de uma queue thread-safe.

## 👨‍💻 Desenvolvedor

**DSantos** - Desenvolvedor Full Stack  
📧 Email: [contato@dsantosinfo.com.br](mailto:contato@dsantosinfo.com.br)  
🌐 GitHub: [@dsantosinfo.com.br](https://github.com/dsantosinfo)  


---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

## 🤝 Contribuições

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues e pull requests.

---

**Versão:** 1.0.0  
**Data:** 2025-11-11