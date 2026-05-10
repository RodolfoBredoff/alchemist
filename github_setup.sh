#!/bin/bash

# Script para fazer upload inicial do Alchemist para o GitHub
# Execute: chmod +x github_setup.sh && ./github_setup.sh

set -e

echo "╔════════════════════════════════════════════════╗"
echo "║  Setup Git e GitHub para Alchemist            ║"
echo "╚════════════════════════════════════════════════╝"
echo ""

# Cores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Verificar se Git está instalado
if ! command -v git &> /dev/null; then
    echo -e "${RED}Git não está instalado!${NC}"
    echo "Instale com: brew install git"
    exit 1
fi

echo -e "${GREEN}✓ Git instalado${NC}"

# Verificar se já é um repositório Git
if [ -d ".git" ]; then
    echo -e "${YELLOW}⚠ Este diretório já é um repositório Git${NC}"
    read -p "Deseja continuar mesmo assim? (s/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Ss]$ ]]; then
        echo "Operação cancelada."
        exit 0
    fi
else
    echo ""
    echo "Inicializando repositório Git..."
    git init
    echo -e "${GREEN}✓ Repositório Git inicializado${NC}"
fi

# Adicionar arquivos
echo ""
echo "Adicionando arquivos ao Git..."
git add .
echo -e "${GREEN}✓ Arquivos adicionados${NC}"

# Criar commit
echo ""
echo "Criando commit inicial..."
git commit -m "Initial commit: Alchemist - Conversor Universal de Arquivos

- Conversor de ebooks (EPUB, PDF, AZW3, MOBI, KPF, IBA)
- Conversor de documentos (TXT, DOCX, RTF)
- Conversor de mídia (vídeo/áudio)
- Interface CLI interativa
- Sistema de concatenação de arquivos
- Documentação completa em português"

echo -e "${GREEN}✓ Commit criado${NC}"

# Solicitar username do GitHub
echo ""
echo "════════════════════════════════════════════════"
read -p "Digite seu username do GitHub: " GITHUB_USER

if [ -z "$GITHUB_USER" ]; then
    echo -e "${RED}Username não pode ser vazio!${NC}"
    exit 1
fi

# Adicionar remote
REPO_URL="https://github.com/${GITHUB_USER}/alchemist.git"
echo ""
echo "Configurando repositório remoto..."
echo "URL: $REPO_URL"

if git remote | grep -q "origin"; then
    echo -e "${YELLOW}⚠ Remote 'origin' já existe. Atualizando...${NC}"
    git remote set-url origin "$REPO_URL"
else
    git remote add origin "$REPO_URL"
fi

echo -e "${GREEN}✓ Repositório remoto configurado${NC}"

# Renomear branch para main
echo ""
echo "Configurando branch principal..."
git branch -M main
echo -e "${GREEN}✓ Branch renomeada para 'main'${NC}"

# Instruções finais
echo ""
echo "════════════════════════════════════════════════"
echo -e "${GREEN}Setup concluído!${NC}"
echo ""
echo "📋 PRÓXIMOS PASSOS:"
echo ""
echo "1. Crie o repositório no GitHub:"
echo "   https://github.com/new"
echo ""
echo "   Nome: alchemist"
echo "   Descrição: 🧪 Conversor universal de arquivos"
echo "   ⚠️  NÃO marque 'Initialize with README'"
echo ""
echo "2. Após criar o repositório, execute:"
echo -e "   ${YELLOW}git push -u origin main${NC}"
echo ""
echo "3. Acesse seu repositório:"
echo "   https://github.com/${GITHUB_USER}/alchemist"
echo ""
echo "════════════════════════════════════════════════"
echo ""
echo -e "${YELLOW}Deseja fazer push agora? (s/n):${NC}"
read -p "" -n 1 -r
echo

if [[ $REPLY =~ ^[Ss]$ ]]; then
    echo ""
    echo "Fazendo push para o GitHub..."
    echo ""
    git push -u origin main
    
    if [ $? -eq 0 ]; then
        echo ""
        echo -e "${GREEN}✓ Push realizado com sucesso!${NC}"
        echo ""
        echo "🎉 Seu projeto está no GitHub!"
        echo "   https://github.com/${GITHUB_USER}/alchemist"
    else
        echo ""
        echo -e "${RED}✗ Erro no push${NC}"
        echo ""
        echo "Possíveis soluções:"
        echo "1. Certifique-se que criou o repositório no GitHub"
        echo "2. Configure autenticação (Personal Access Token ou SSH)"
        echo "3. Tente novamente: git push -u origin main"
    fi
else
    echo ""
    echo "Push cancelado. Execute quando estiver pronto:"
    echo "  git push -u origin main"
fi

echo ""
echo "════════════════════════════════════════════════"
echo ""
