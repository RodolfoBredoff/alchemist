#!/bin/bash

# Alchemist Update Script
# Atualiza o Alchemist para a versão mais recente

set -e

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Função para imprimir mensagens coloridas
print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_header() {
    echo -e "${CYAN}"
    echo "╔═══════════════════════════════════════════════╗"
    echo "║         🧪 ALCHEMIST UPDATE 🧪               ║"
    echo "║      Universal File Converter                 ║"
    echo "╚═══════════════════════════════════════════════╝"
    echo -e "${NC}"
}

# Verifica se está no diretório correto
check_directory() {
    if [ ! -f "setup.py" ] || [ ! -d "alchemist" ]; then
        print_error "Este script deve ser executado no diretório raiz do Alchemist"
        print_info "Navegue até o diretório onde você clonou o projeto e execute novamente"
        exit 1
    fi
}

# Verifica se o Alchemist está instalado
check_installation() {
    if ! command -v alchemist &> /dev/null; then
        print_error "Alchemist não está instalado"
        print_info "Execute ./install.sh primeiro para instalar"
        exit 1
    fi
}

# Detecta o modo de instalação
detect_installation_mode() {
    local pip_show_output=$(pip3 show alchemist 2>/dev/null || echo "")
    
    if [ -z "$pip_show_output" ]; then
        print_error "Alchemist não encontrado via pip"
        return 1
    fi
    
    local location=$(echo "$pip_show_output" | grep "Location:" | cut -d' ' -f2)
    local editable=$(echo "$pip_show_output" | grep "Editable project location:" | cut -d' ' -f4-)
    
    if [ -n "$editable" ]; then
        echo "editable"
    else
        echo "normal"
    fi
}

# Atualiza o repositório
update_repository() {
    print_info "Atualizando repositório..."
    
    if [ -d ".git" ]; then
        # Salva mudanças locais se houver
        if ! git diff-index --quiet HEAD -- 2>/dev/null; then
            print_warning "Você tem mudanças locais não commitadas"
            read -p "Deseja salvá-las em stash antes de atualizar? (s/N): " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Ss]$ ]]; then
                git stash
                print_success "Mudanças salvas em stash"
            fi
        fi
        
        # Puxa as mudanças
        git pull origin main
        print_success "Repositório atualizado"
    else
        print_warning "Não é um repositório Git. Pulando atualização do código..."
    fi
}

# Reinstala o pacote
reinstall_package() {
    local mode=$1
    
    print_info "Atualizando instalação do Alchemist..."
    
    if [ "$mode" = "editable" ]; then
        print_info "Modo de desenvolvimento detectado"
        print_success "Não é necessário reinstalar! As mudanças já estão ativas ✨"
    else
        print_info "Modo normal detectado - reinstalando..."
        pip3 install --upgrade --force-reinstall .
        print_success "Alchemist reinstalado com sucesso"
    fi
}

# Verifica a versão
show_version() {
    print_info "Verificando versão instalada..."
    local version=$(python3 -c "import sys; sys.path.insert(0, '.'); from alchemist import __version__; print(__version__)" 2>/dev/null || echo "desconhecida")
    print_success "Versão atual: ${CYAN}${version}${NC}"
}

# Função principal
main() {
    print_header
    
    # Verifica diretório
    check_directory
    
    # Verifica instalação
    check_installation
    
    # Detecta modo de instalação
    print_info "Detectando modo de instalação..."
    local install_mode=$(detect_installation_mode)
    
    if [ "$install_mode" = "editable" ]; then
        print_success "Modo: ${GREEN}Desenvolvimento (editável)${NC}"
    else
        print_success "Modo: ${YELLOW}Usuário (normal)${NC}"
    fi
    
    echo ""
    
    # Atualiza repositório
    update_repository
    
    echo ""
    
    # Reinstala se necessário
    reinstall_package "$install_mode"
    
    echo ""
    
    # Mostra versão
    show_version
    
    echo ""
    print_success "Atualização concluída!"
    print_info "Execute ${CYAN}alchemist${NC} para usar"
    echo ""
}

# Executa
main
