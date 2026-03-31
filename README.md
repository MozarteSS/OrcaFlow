# ORCA Processor - Cálculos de Química Quântica

## 📋 Descrição
Sistema automatizado para executar e analisar cálculos de química quântica usando ORCA via WSL no Windows.

## 🎯 Funcionalidades
- ✅ Execução automática de cálculos ORCA
- ✅ Otimização de geometrias moleculares
- ✅ Análise automática de resultados
- ✅ Comparação de métodos computacionais
- ✅ Extração de energias e geometrias otimizadas

## 🛠️ Requisitos
- Python 3.7+
- WSL (Windows Subsystem for Linux)
- ORCA 6.x instalado no WSL
- Bibliotecas: `subprocess`, `re`, `os`

## 📁 Estrutura do Projeto
```
Orca_process/
├── main_orca.ipynb          # Notebook principal
├── src/
│   ├── orca_runner.py       # Módulo para execução ORCA
│   ├── result_analyzer.py   # Módulo para análise
│   └── utils.py             # Utilitários
├── examples/
│   ├── water_optimization.py
│   └── sample_inputs/
├── results/
├── tests/
└── docs/
```

## 🚀 Como Usar
1. Clone o repositório
2. Configure o caminho do ORCA no WSL
3. Execute o notebook `main_orca.ipynb`
4. Analise os resultados na pasta `results/`

## 📊 Exemplo de Uso
```python
from src.orca_runner import run_orca_calculation
from src.result_analyzer import analyze_output

# Executar cálculo
result = run_orca_calculation('water', 'B3LYP', 'def2-SVP', optimize=True)

# Analisar resultado
analysis = analyze_output(result['output_file'])
print(f"Energia: {analysis['energy']} Hartrees")
```

## 🤝 Contribuições
Contribuições são bem-vindas! Abra uma issue ou pull request.

## 📄 Licença
MIT License
