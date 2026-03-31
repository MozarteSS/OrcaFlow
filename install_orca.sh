#!/bin/bash
# =========================================================
# Script de instalação do ORCA 6.1.0 no WSL (Ubuntu/Debian)
# =========================================================

# Caminho onde ORCA será instalado
INSTALL_DIR=$HOME/opt/orca-6.1.0

# URL de download – ajuste com o link exato do forum do ORCA
# Você precisa baixar manualmente via navegador (login no forum),
# depois mover o arquivo para ~/Downloads e manter o nome igual.
ORCA_TAR=~/Downloads/orca_6_1_0_linux_x86-64_shared_openmpi418.tar.xz

orca_6_1_0_linux_x86-64_shared_openmpi418

# Verifica se o arquivo existe
if [ ! -f "$ORCA_TAR" ]; then
    echo "❌ Arquivo $ORCA_TAR não encontrado."
    echo "Baixe do ORCA Forum (Linux x86-64 Installer Version) e coloque em ~/Downloads"
    exit 1
fi

# Cria pasta de destino
mkdir -p $HOME/opt
cd $HOME/opt

# Descompacta
echo "📦 Extraindo ORCA..."
tar -xJvf $ORCA_TAR
mv orca_6_1_0_linux_x86-64_shared_openmpi418 $INSTALL_DIR

# Configura variáveis de ambiente
echo "🔧 Configurando variáveis de ambiente..."
if ! grep -q "ORCA_HOME" ~/.bashrc; then
    echo "" >> ~/.bashrc
    echo "# ORCA 6.1.0" >> ~/.bashrc
    echo "export ORCA_HOME=$INSTALL_DIR" >> ~/.bashrc
    echo "export PATH=\$ORCA_HOME:\$PATH" >> ~/.bashrc
    echo "export LD_LIBRARY_PATH=\$ORCA_HOME:\$LD_LIBRARY_PATH" >> ~/.bashrc
fi

# Atualiza sessão atual
source ~/.bashrc

echo "✅ ORCA 6.1.0 instalado em $INSTALL_DIR"
echo "Teste com: orca"
