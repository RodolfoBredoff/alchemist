# 🧪 Alchemist - Conversor Universal de Arquivos

Uma ferramenta poderosa e interativa de linha de comando para converter arquivos entre múltiplos formatos, incluindo ebooks, documentos e arquivos de mídia.

## ✨ Funcionalidades

- 📚 **Conversão de Ebooks**: EPUB, PDF, AZW3, MOBI, KPF, IBA
- 📄 **Conversão de Documentos**: DOCX, RTF, TXT
- 🎬 **Conversão de Mídia**: Vídeo ↔ Áudio (MP4, AVI, MOV, MKV, WEBM ↔ MP3, WAV, AAC)
- 🔗 **Concatenação de Arquivos**: Mesclar múltiplos arquivos do mesmo formato
- 🎨 **CLI Interativo**: Interface bonita e amigável com barras de progresso
- 🚀 **Instalação Fácil**: Instale via pip ou script shell
- 💪 **Suporte a Arquivos Grandes**: Processa arquivos de qualquer tamanho eficientemente

## 📋 Índice

- [Instalação](#instalação)
- [Atualização](#atualização)
- [Requisitos](#requisitos)
- [Uso](#uso)
- [Formatos Suportados](#formatos-suportados)
- [Exemplos](#exemplos)
- [Concatenação](#concatenação)
- [Solução de Problemas](#solução-de-problemas)
- [Contribuindo](#contribuindo)
- [Licença](#licença)

## 🔧 Instalação

### Método 1: Instalação para Usuários (Recomendado)

```bash
# Clone o repositório
git clone https://github.com/RodolfoBredoff/alchemist.git
cd alchemist

# Instale com pip
pip3 install .
```

### Método 2: Instalação para Desenvolvimento

**Use este modo se você vai modificar o código:**

```bash
# Clone o repositório
git clone https://github.com/RodolfoBredoff/alchemist.git
cd alchemist

# Instale em modo editável (-e)
pip3 install -e .
```

✨ **Vantagem:** Com o modo `-e`, as mudanças no código são aplicadas automaticamente, sem precisar reinstalar!

### Método 3: Usando o Script de Instalação

```bash
# Clone o repositório
git clone https://github.com/RodolfoBredoff/alchemist.git
cd alchemist

# Execute o instalador
chmod +x install.sh
./install.sh
```

### Método 4: Instalação Direta do GitHub

```bash
curl -sSL https://raw.githubusercontent.com/RodolfoBredoff/alchemist/main/install.sh | bash
```

## 🔄 Atualização

### Se instalou com pip normal:

```bash
cd alchemist
git pull origin main
pip3 install --upgrade --force-reinstall .
```

### Se instalou em modo desenvolvimento (-e):

```bash
cd alchemist
git pull origin main
# Pronto! As mudanças já estão ativas
```

### Usando o script de atualização:

```bash
# No diretório do projeto
./update.sh

# Ou de qualquer lugar
bash <(curl -sSL https://raw.githubusercontent.com/RodolfoBredoff/alchemist/main/update.sh)
```

📚 **Documentação extra:** Guias detalhados (instalação, atualização, GitHub etc.) ficam na pasta **`doc/`** apenas no seu computador — essa pasta **não é enviada ao GitHub** (veja [.gitignore](.gitignore)). Após trabalhar localmente neste repositório, use os `.md` em `doc/` como referência.

## 📦 Requisitos

### Visão rápida: o que instalar

| O quê | Como | Para quê |
|--------|------|----------|
| **Python ≥ 3.8** | [python.org](https://www.python.org/) ou gerenciador do SO | Rodar o Alchemist |
| **Dependências Python** | `pip3 install -r requirements.txt` (ou `pip3 install .` / `pip3 install -e .`) | Bibliotecas usadas pelo código (`ebooklib`, `PyPDF2`, `Rich`, etc.) |
| **Calibre** (`ebook-convert` no PATH) | Ver tabela abaixo | **EPUB→PDF**, PDF↔EPUB em várias rotas, **MOBI/AZW3/KPF/IBA**, etc. |
| **FFmpeg** (`ffmpeg` no PATH) | Ver tabela abaixo | Vídeo/áudio e concatenação de mídia *(o pacote `ffmpeg-python` só chama esse executável)* |
| **Pandoc** (`pandoc` no PATH) | Ver tabela abaixo | Recomendado para conversões de documentos via `pypandoc` |
| **libmagic** (opcional) | Ver tabela abaixo | Se o pacote `python-magic` reclamar ao detectar tipo de arquivo |

> **Importante:** Calibre, FFmpeg e Pandoc **não** entram pelo `requirements.txt`; são programas instalados no sistema (ou via Homebrew/apt). Os detalhes e comandos também estão comentados no topo do arquivo [requirements.txt](requirements.txt).

---

### Ambiente Python

- Python **3.8 ou superior**
- **pip** (`pip3`)

Instale todas as bibliotecas listadas em `requirements.txt`:

```bash
cd alchemist
pip3 install -r requirements.txt
```

Pacotes instalados pelo pip (resumo):

- **Ebooks/HTML:** `ebooklib`, `beautifulsoup4`
- **PDF:** `PyPDF2`
- **Imagens:** `Pillow`
- **Documentos:** `python-docx`, `striprtf`, `pypandoc` *(precisa do **Pandoc** instalado no sistema para funcionar de fato)* 
- **Mídia:** `ffmpeg-python` *(precisa do **FFmpeg** instalado)* 
- **CLI:** `questionary`, `rich`
- **Detecção de tipo de arquivo:** `python-magic` *(em alguns sistemas exige também **libmagic**)* 

Ao instalar o projeto com `pip3 install .` ou `pip3 install -e .`, essas mesmas dependências são puxadas automaticamente.

---

### Programas externos (instalação no sistema)

Esses comandos devem ficar disponíveis no terminal (`which ebook-convert`, `which ffmpeg`, `which pandoc`).

#### Calibre — obrigatório para várias conversões de ebook

Inclui o utilitário **`ebook-convert`**. Sem o Calibre, por exemplo **não há EPUB→PDF** no fluxo atual do projeto.

**macOS (Homebrew):**
```bash
brew install --cask calibre
```

**Ubuntu / Debian:**
```bash
sudo apt update
sudo apt install calibre
```

**Windows:**
Instale pelo site [calibre-ebook.com/download](https://calibre-ebook.com/download).

#### FFmpeg — necessário para vídeo e áudio

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu / Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
Baixe em [ffmpeg.org/download](https://ffmpeg.org/download.html).

#### Pandoc — recomendado para documentos (DOCX/RTF com `pypandoc`)

**macOS:**
```bash
brew install pandoc
```

**Ubuntu / Debian:**
```bash
sudo apt install pandoc
```

**Windows:**
Baixe em [pandoc.org/installing.html](https://pandoc.org/installing.html).

#### libmagic — só se `python-magic` falhar

**macOS:**
```bash
brew install libmagic
```

**Ubuntu / Debian:**
```bash
sudo apt install libmagic1
```

---

### Exemplo: instalar “tudo” de uma vez (Mac com Homebrew)

```bash
brew install ffmpeg pandoc libmagic
brew install --cask calibre
```

Depois, no projeto:

```bash
pip3 install -r requirements.txt
pip3 install -e .
```

(substitua `-e .` por `.` se não for desenvolver no código.)

## 🚀 Uso

### Modo Interativo

Simplesmente execute o comando:

```bash
alchemist
```

A interface interativa irá guiá-lo através de:
1. Seleção de um arquivo para converter ou concatenar
2. Escolha do formato de saída
3. Monitoramento do progresso da conversão
4. Localização do arquivo de saída

### Opções do Menu Principal

- **Converter um arquivo**: Converte um único arquivo para outro formato
- **Concatenar arquivos**: Mesclar múltiplos arquivos do mesmo formato
- **Mostrar formatos suportados**: Exibir todas as conversões de formato disponíveis
- **Sair**: Fechar a aplicação

## 📊 Formatos Suportados

### Formatos de Ebook

| Formato de Entrada | Formatos de Saída | Requisitos |
|-------------------|-------------------|------------|
| **EPUB** | PDF*, TXT, MOBI*, AZW3* | ebooklib, Calibre* |
| **PDF** | TXT, EPUB* | PyPDF2, Calibre* |
| **TXT** | EPUB, PDF*, DOCX | ebooklib, Calibre* |
| **AZW3** | EPUB, PDF, TXT, MOBI | Calibre |
| **MOBI** | EPUB, PDF, TXT, AZW3 | Calibre |
| **KPF** | EPUB, PDF, TXT | Calibre |
| **IBA** | EPUB, PDF, TXT | Calibre |

*\*Inclui **EPUB→PDF** (somente com Calibre / `ebook-convert`). Outras células com asterisco também dependem do Calibre, conforme a implementação atual.*

### Formatos de Documento

| Formato de Entrada | Formatos de Saída | Requisitos |
|-------------------|-------------------|------------|
| **TXT** | DOCX, RTF | python-docx |
| **DOCX** | TXT, RTF | python-docx |
| **RTF** | TXT, DOCX | striprtf |

### Formatos de Mídia

| Formato de Entrada | Formatos de Saída | Requisitos |
|-------------------|-------------------|------------|
| **MP4, AVI, MOV, MKV, WEBM** | MP3, WAV, AAC, OGG | FFmpeg |
| **MP3, WAV, AAC** | MP4 (com imagem), Formatos de vídeo | FFmpeg |

### Suporte a Concatenação

Os seguintes formatos suportam concatenação de arquivos:
- **PDF**: Mesclar múltiplos documentos PDF
- **TXT**: Combinar arquivos de texto com separadores
- **EPUB**: Mesclar capítulos de ebook
- **DOCX**: Combinar documentos Word
- **MP3, MP4, e outras mídias**: Juntar arquivos de áudio/vídeo

## 💡 Exemplos

### Exemplo 1: Converter EPUB para PDF

```
$ alchemist

    ╔═══════════════════════════════════════════════╗
    ║           🧪 ALCHEMIST 🧪                     ║
    ║      Universal File Converter                 ║
    ╚═══════════════════════════════════════════════╝

? O que você gostaria de fazer? Converter um arquivo

? Digite o caminho do arquivo que deseja converter: ~/Documents/livro.epub

Arquivo:  livro.epub
Formato:  EPUB
Tamanho:  2.34 MB

? Selecione o formato de saída: PDF

Convertendo para: /caminho/para/conversions/livro_converted.pdf

Convertendo EPUB para PDF... ████████████████████ 100%

╔════════════════════════════════════════════════╗
║ ✓ Conversão bem-sucedida!                     ║
║                                                ║
║ Arquivo de saída: /caminho/para/conversions/livro_converted.pdf
╚════════════════════════════════════════════════╝
```

### Exemplo 2: Extrair Áudio de Vídeo

```
? O que você gostaria de fazer? Converter um arquivo
? Digite o caminho do arquivo que deseja converter: ~/Videos/aula.mp4

? Selecione o formato de saída: MP3

Convertendo MP4 para MP3... ████████████████████ 100%

✓ Conversão bem-sucedida!
Arquivo de saída: /caminho/para/conversions/aula_converted.mp3
```

### Exemplo 3: Concatenar Arquivos PDF

```
? O que você gostaria de fazer? Concatenar arquivos

Digite os caminhos dos arquivos para concatenar:

Arquivo 1: ~/Documents/capitulo1.pdf
✓ Adicionado: capitulo1.pdf
Arquivo 2: ~/Documents/capitulo2.pdf
✓ Adicionado: capitulo2.pdf
Arquivo 3: ~/Documents/capitulo3.pdf
✓ Adicionado: capitulo3.pdf
Arquivo 4: [Pressione Enter para finalizar]

Concatenando 3 arquivos...
Saída: /caminho/para/conversions/concatenated_20260510_140523.pdf

Concatenando arquivos PDF... ████████████████████ 100%

✓ Concatenação bem-sucedida!
```

## 🔗 Concatenação

Alchemist suporta a mesclagem de múltiplos arquivos do mesmo formato:

### Formatos de Concatenação Suportados

- **PDF**: Mescla páginas de múltiplos PDFs em um único documento
- **TXT**: Combina arquivos de texto com linhas separadoras
- **EPUB**: Mescla capítulos preservando a estrutura
- **DOCX**: Combina documentos Word com quebras de página
- **Arquivos de Mídia**: Junta arquivos de vídeo ou áudio sequencialmente

### Como Concatenar

1. Selecione "Concatenar arquivos" no menu principal
2. Digite os caminhos para 2 ou mais arquivos (mesmo formato)
3. Pressione Enter com um caminho vazio quando terminar
4. O arquivo mesclado é salvo na pasta `conversions/`

## 🐛 Solução de Problemas

### Erro "FFmpeg not found"

Instale o FFmpeg usando as instruções na seção [Requisitos](#requisitos).

### Erro "Calibre not found"

Instale o Calibre para conversões avançadas de ebook. Veja [Requisitos](#requisitos).

### Erro "Format not supported"

Verifique a tabela de formatos suportados. Algumas conversões requerem ferramentas externas como Calibre ou FFmpeg.

### Erro "Permission denied"

Certifique-se de ter permissões de leitura para os arquivos de entrada e permissões de escrita para o diretório de saída.

### Conversão Lenta

Arquivos grandes (especialmente vídeos de alta qualidade) levam tempo para converter. A barra de progresso mostra o status atual.

### Qualidade do Arquivo de Saída

Para conversões de vídeo, você pode modificar as configurações de qualidade no código-fonte ou aguardar futuras opções de CLI.

## 🛠 Desenvolvimento

### Estrutura do Projeto

```
alchemist/
├── alchemist/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py              # CLI interface
│   ├── converters/
│   │   ├── base.py         # Base converter class
│   │   ├── document.py     # Document converter
│   │   ├── ebook.py        # Ebook converter
│   │   ├── media.py        # Media converter
│   │   ├── calibre.py      # Calibre integration
│   │   └── registry.py     # Converter registry
│   ├── concatenator.py     # File concatenation
│   └── utils.py            # Utilities
├── setup.py
├── pyproject.toml
├── requirements.txt
├── install.sh
├── update.sh
├── CONTRIBUTING.md
└── README.md
```

*(Opcional, só na sua máquina: pasta `doc/` com guias extras — não é enviada ao GitHub; veja [.gitignore](.gitignore).)*

### Executando do Código-Fonte

```bash
# Clone o repositório
git clone https://github.com/seuusuario/alchemist.git
cd alchemist

# Instale em modo de desenvolvimento
pip install -e .

# Execute
alchemist

# Ou execute como módulo
python -m alchemist
```

### Executando Testes

```bash
# Instale dependências de desenvolvimento
pip install -e ".[dev]"

# Execute os testes
pytest
```

## 🤝 Contribuindo

Contribuições são bem-vindas! Veja como você pode ajudar:

1. Faça um fork do repositório
2. Crie uma branch de funcionalidade (`git checkout -b feature/funcionalidade-incrivel`)
3. Commit suas mudanças (`git commit -m 'Adiciona funcionalidade incrível'`)
4. Faça push para a branch (`git push origin feature/funcionalidade-incrivel`)
5. Abra um Pull Request

### Áreas para Contribuição

- Adicionar suporte para mais formatos de arquivo
- Melhorar qualidade e velocidade de conversão
- Adicionar modo de argumentos de linha de comando (não-interativo)
- Criar testes unitários
- Melhorar documentação
- Adicionar localização/traduções

## 📝 Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🙏 Agradecimentos

- [ebooklib](https://github.com/aerkalov/ebooklib) - EPUB manipulation
- [PyPDF2](https://github.com/py-pdf/pypdf) - PDF operations
- [python-docx](https://github.com/python-openxml/python-docx) - DOCX handling
- [FFmpeg](https://ffmpeg.org/) - Media conversion
- [Calibre](https://calibre-ebook.com/) - Ebook management
- [Rich](https://github.com/Textualize/rich) - Beautiful terminal output
- [Questionary](https://github.com/tmbo/questionary) - Interactive CLI

## 📧 Contato

Para perguntas, problemas ou sugestões, por favor abra uma issue no GitHub.

## 🗺 Roadmap

- [ ] Modo de argumentos de linha de comando para automação
- [ ] Conversão em lote (múltiplos arquivos de uma vez)
- [ ] Seleção de diretório de saída personalizado
- [ ] Presets de qualidade/configurações de conversão
- [ ] Salvamento de progresso para conversões interrompidas
- [ ] Suporte a OCR para PDFs escaneados
- [ ] Conversão de formatos de imagem
- [ ] Suporte a formatos de arquivo (ZIP, RAR, etc.)
- [ ] Integração com armazenamento em nuvem
- [ ] Versão GUI

---

Desenvolvido por Rodolfo Morais
