"""
Módulo para análise de resultados ORCA
"""
import re
import os
from typing import Dict, List, Optional, Tuple
import matplotlib.pyplot as plt
import numpy as np

class ORCAAnalyzer:
    """Classe para analisar saídas do ORCA"""
    
    def __init__(self, output_file: str):
        self.output_file = output_file
        self.content = self._read_output()
        
    def _read_output(self) -> str:
        """Lê arquivo de saída"""
        if not os.path.exists(self.output_file):
            raise FileNotFoundError(f"Arquivo não encontrado: {self.output_file}")
        
        with open(self.output_file, 'r') as f:
            return f.read()
    
    def get_calculation_status(self) -> str:
        """Verifica status do cálculo"""
        if "ORCA TERMINATED NORMALLY" in self.content:
            return "SUCCESS"
        elif "ORCA finished by error termination" in self.content:
            return "ERROR"
        else:
            return "UNKNOWN"
    
    def get_final_energy(self) -> Optional[float]:
        """Extrai energia final"""
        pattern = r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)"
        match = re.search(pattern, self.content)
        return float(match.group(1)) if match else None
    
    def get_execution_time(self) -> Dict:
        """Extrai tempo de execução"""
        pattern = r"TOTAL RUN TIME:\s+(\d+)\s+days\s+(\d+)\s+hours\s+(\d+)\s+minutes\s+(\d+)\s+seconds\s+(\d+)\s+msec"
        match = re.search(pattern, self.content)
        
        if match:
            days, hours, minutes, seconds, msec = map(int, match.groups())
            total_seconds = days*24*3600 + hours*3600 + minutes*60 + seconds + msec/1000
            return {
                'days': days,
                'hours': hours,
                'minutes': minutes,
                'seconds': seconds,
                'milliseconds': msec,
                'total_seconds': total_seconds,
                'formatted': f"{minutes}min {seconds}s {msec}ms"
            }
        return {}
    
    def get_optimized_geometry(self) -> List[Tuple[str, float, float, float]]:
        """Extrai geometria otimizada"""
        geometry = []
        
        # Encontrar seção de coordenadas finais
        start = self.content.find("CARTESIAN COORDINATES (ANGSTROEM)")
        if start == -1:
            return geometry
        
        section = self.content[start:start+1000]
        lines = section.split('\n')
        
        for line in lines[2:]:  # Pular cabeçalho
            if line.strip() and not line.startswith('-'):
                parts = line.strip().split()
                if len(parts) >= 4 and parts[0] in ['O', 'H', 'C', 'N', 'S', 'P']:
                    atom = parts[0]
                    x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                    geometry.append((atom, x, y, z))
                elif len(parts) == 0:
                    break
        
        return geometry
    
    def check_convergence(self) -> bool:
        """Verifica se otimização convergiu"""
        return "THE OPTIMIZATION HAS CONVERGED" in self.content
    
    def get_method_info(self) -> Dict:
        """Extrai informações do método"""
        info = {}
        
        if "B3LYP" in self.content:
            info['method'] = "B3LYP"
        elif "HF" in self.content:
            info['method'] = "HF"
        
        if "def2-SVP" in self.content:
            info['basis'] = "def2-SVP"
        elif "STO-3G" in self.content:
            info['basis'] = "STO-3G"
        elif "3-21G" in self.content:
            info['basis'] = "3-21G"
        
        if "GEOMETRY OPTIMIZATION" in self.content:
            info['job_type'] = "Optimization"
        
        return info

def analyze_output(output_file: str) -> Dict:
    """Função conveniente para análise completa"""
    
    analyzer = ORCAAnalyzer(output_file)
    
    return {
        'status': analyzer.get_calculation_status(),
        'energy': analyzer.get_final_energy(),
        'time': analyzer.get_execution_time(),
        'geometry': analyzer.get_optimized_geometry(),
        'converged': analyzer.check_convergence(),
        'method_info': analyzer.get_method_info(),
        'file': output_file
    }



def plot_uv_vis_spectrum(output_file: str, title: str):
    """
    Analisa o arquivo de saída do ORCA e plota o espectro UV-Vis.
    
    Args:
        output_file (str): O caminho para o arquivo .out do ORCA.
        title (str): O título do gráfico.
    """
    wavelengths = []
    intensities = []
    
    try:
        with open(output_file, 'r') as f:
            lines = f.readlines()
            
            # Percorrer o arquivo para encontrar os dados do espectro
            start_reading = False
            for line in lines:
                if "ABSORPTION SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS" in line:
                    start_reading = True
                    continue
                
                if start_reading and "STATE" in line:
                    # A linha com o estado excitado contém a energia de transição e a intensidade
                    parts = line.split()
                    try:
                        # Energia em eV (Electron Volts)
                        energy_ev = float(parts[4])
                        # Força do oscilador (Oscillator Strength)
                        oscillator_strength = float(parts[5])
                        
                        # Converter energia (eV) para comprimento de onda (nm)
                        # Fórmula: lambda(nm) = 1239.842 / E(eV)
                        wavelength = 1239.842 / energy_ev
                        
                        wavelengths.append(wavelength)
                        intensities.append(oscillator_strength)
                        
                    except (ValueError, IndexError):
                        continue # Pula linhas que não contêm dados numéricos
                
                if start_reading and "----------------------------------------" in line:
                    break # Fim da seção do espectro

    except FileNotFoundError:
        print(f"Erro: O arquivo {output_file} não foi encontrado.")
        return

    # Criar o gráfico
    if wavelengths and intensities:
        # Criar picos Gaussianos para simular o espectro
        x = np.linspace(min(wavelengths) - 20, max(wavelengths) + 20, 1000)
        y = np.zeros_like(x)
        
        # Largura dos picos (meia largura a altura máxima, FWHM)
        fwhm = 10 
        sigma = fwhm / (2 * np.sqrt(2 * np.log(2)))
        
        for wl, intensity in zip(wavelengths, intensities):
            y += intensity * np.exp(-((x - wl) ** 2) / (2 * sigma ** 2))
            
        plt.figure(figsize=(10, 6))
        plt.plot(x, y, label='Espectro UV-Vis Teórico', color='blue')
        
        # Adicionar os picos discretos como marcadores
        plt.stem(wavelengths, intensities, linefmt=':', markerfmt='o', basefmt=' ', label='Transições Discretas')
        
        plt.title(title)
        plt.xlabel('Comprimento de Onda (nm)')
        plt.ylabel('Força do Oscilador')
        plt.legend()
        plt.grid(True)
        plt.show()
    else:
        print("A seção de espectro UV-Vis não foi encontrada no arquivo de saída.")



import matplotlib.pyplot as plt
import numpy as np

def plot_ir_spectrum(output_file: str, title: str):
    """
    Analisa o arquivo de saída do ORCA e plota o espectro de Infravermelho.
    
    Args:
        output_file (str): O caminho para o arquivo .out do ORCA.
        title (str): O título do gráfico.
    """
    frequencies = []
    ir_intensities = []
    
    try:
        with open(output_file, 'r') as f:
            lines = f.readlines()
            
            # Percorrer o arquivo para encontrar a seção IR SPECTRUM
            in_ir_section = False
            for line in lines:
                if "IR SPECTRUM" in line:
                    in_ir_section = True
                    continue
                
                if in_ir_section:
                    # Tentar extrair os dados. As linhas de dados começam com um número e ":"
                    if line.strip().startswith("Mode"):
                      continue
                    
                    if ":" in line and len(line.split()) > 4:
                        try:
                            parts = line.split()
                            # A frequência está na 2ª coluna (índice 1)
                            frequency = float(parts[1])
                            # A intensidade está na 4ª coluna (índice 3)
                            ir_intensity = float(parts[3])
                            
                            frequencies.append(frequency)
                            ir_intensities.append(ir_intensity)
                        except (ValueError, IndexError):
                            # Se a linha não for uma linha de dados válida, pare de ler
                            in_ir_section = False
                            break
    except FileNotFoundError:
        print(f"Erro: O arquivo {output_file} não foi encontrado.")
        return

    # Criar o gráfico somente se houver dados
    if frequencies and ir_intensities:
        # Criar picos Gaussianos para simular o espectro
        x = np.linspace(min(frequencies) - 100, max(frequencies) + 100, 1000)
        y = np.zeros_like(x)
        
        # Ajuste a largura dos picos. Valores comuns para FWHM são 5 a 20.
        fwhm = 10 
        sigma = fwhm / (2 * np.sqrt(2 * np.log(2)))
        
        for freq, intensity in zip(frequencies, ir_intensities):
            # A intensidade é a altura do pico
            y += intensity * np.exp(-((x - freq) ** 2) / (2 * sigma ** 2))
            
        plt.figure(figsize=(10, 6))
        plt.plot(x, y, label='Espectro IR Teórico', color='red')
        
        # Adicionar os picos discretos como hastes
        plt.stem(frequencies, ir_intensities, linefmt=':', markerfmt='o', basefmt=' ', label='Modos Vibracionais')
        
        plt.title(title)
        plt.xlabel('Frequência (cm⁻¹)')
        plt.ylabel('Intensidade (km/mol)')
        plt.legend()
        plt.grid(True)
        plt.show()
    else:
        print("A seção de espectro IR não foi encontrada ou não contém dados válidos.")