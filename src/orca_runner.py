"""
Módulo para execução de cálculos ORCA
"""
import subprocess
import os
import time
from typing import Dict, List, Tuple, Optional

class ORCARunner:
    """Classe para executar cálculos ORCA via WSL"""
    
    def __init__(self, orca_path: str = "/home/ssmoz/opt/orca-6.1.0/orca"):
        self.orca_path = orca_path
        
    def create_input_file(self, 
                         molecule_name: List[str],
                         coordinates: List[Tuple[str, float, float, float]],
                         method: str = "B3LYP",
                         correction: str = "D3BJ",
                         aceleration: str = "RIJCOSX",
                         basis: str = "def2-SVP",
                         job_type: str = "Opt",
                         conv_grid: str = "TightSCF",
                         charge: int = 0,
                         multiplicity: int = 1,
                         nprocs: Optional[int] = None,
                         block: Optional[str] = None) -> str:
        
        """Cria arquivo de entrada ORCA"""
        directory_ = molecule_name
        file_ = molecule_name

        create_dir = f"results/{directory_}/{job_type}"
        create_dir = create_dir.replace(" ", "_")
        
        if not os.path.exists(create_dir):
            os.makedirs(create_dir)
        input_file = f"{create_dir}/{file_}.inp"

        # Cabeçalho
        content = f"# {molecule_name} - {method}/{basis} {job_type}\n"
        content += f"! {method} {correction} {aceleration} {basis} {job_type} {conv_grid}\n"
        content += f"! LARGEPRINT\n\n"

        # Bloco opicional
        if block: 
            content += f"{block}\n\n"
        
        # Paralelização (se especificado)
        if nprocs and nprocs > 1:
            content += f"%pal\n  nprocs {nprocs}\nend\n\n"

        # Alocação de memória (5 GB por processo)
        content += f"%maxcore 5000\n\n"

        # Geração de arquivos molden (desativado por padrão)
        #content += f"%moldenfiles true\n\n"
        
        # Coordenadas
        content += f"* xyz {charge} {multiplicity}\n"
        for atom, x, y, z in coordinates:
            content += f"{atom}  {x:12.6f}  {y:12.6f}  {z:12.6f}\n"
        content += "*\n"
        
        # Salvar arquivo
        with open(input_file, 'w') as f:
            f.write(content)
        
        print(content)
            
        return input_file
    
    def run_calculation(self, input_file: str, timeout: int = 10800) -> Dict:
        """
        Executa cálculo ORCA, opcionalmente em paralelo.
        """
        output_file = input_file.replace('.inp', '.out')
        start_time = time.time()
        
        try:
            # Comando base para o ORCA
            command_base = [self.orca_path, input_file]
            command = ['wsl'] + command_base
            #print(command)
            
            process = subprocess.run(command, capture_output=True, text=True, timeout=timeout, encoding="utf-8")
            execution_time = time.time() - start_time
            print(process.stdout)  # Imprime a saída padrão para depuração

            if process.returncode == 0:
                # Salvar saída se o cálculo for bem-sucedido
                with open(output_file, 'w') as f:
                    f.write(process.stdout)
                
                print("Cálculo ORCA concluído com sucesso! ✅")
                
                return {
                    'success': True,
                    'output_file': output_file,
                    'execution_time': execution_time,
                    'stdout': process.stdout,
                    'stderr': process.stderr
                }
            else:
                # Se houver um erro, imprime a saída de erro e o código de retorno
                print(f"❌ Erro no cálculo ORCA! Código de retorno: {process.returncode}")
                if process.stderr:
                    print("--- Saída de Erro (stderr) ---")
                    print(process.stderr)
                    print("-----------------------------")
                
                return {
                    'success': False,
                    'output_file': output_file,
                    'execution_time': execution_time,
                    'stdout': process.stdout,
                    'stderr': process.stderr,
                    'return_code': process.returncode
                }
                
        except subprocess.TimeoutExpired:
            print(f"⌛ O cálculo excedeu o tempo limite de {timeout} segundos.")
            return {
                'success': False,
                'output_file': None,
                'execution_time': time.time() - start_time,
                'error': 'Timeout',
                'timeout': timeout
            }
        except FileNotFoundError:
            print("🚨 Erro: O executável do ORCA ou o arquivo de entrada não foram encontrados.")
            return {
                'success': False,
                'output_file': None,
                'execution_time': time.time() - start_time,
                'error': "Arquivo não encontrado."
            }
        except Exception as e:
            print(f"⚠️ Ocorreu um erro inesperado: {str(e)}")
            return {
                'success': False,
                'output_file': None,
                'execution_time': time.time() - start_time,
                'error': str(e)
            }


def run_orca_calculation(molecule_name: List[str], 
                        method: str,
                        correction: str,
                        aceleration: str,
                        basis: str,
                        job_type: str,
                        conv_grid: str,
                        charge: int,
                        multiplicity: int, 
                        coordinates: List[Tuple[str, float, float, float]],
                        nprocs: Optional[int] = None,
                        block: Optional[str] = None) -> Dict:
    
    """Função conveniente para executar cálculo ORCA"""
    
    runner = ORCARunner()
        
    input_file = runner.create_input_file(
        molecule_name=molecule_name,
        coordinates=coordinates,
        method=method,
        correction=correction,
        aceleration=aceleration,
        basis=basis,
        job_type=job_type,
        conv_grid=conv_grid,
        charge=charge,
        multiplicity=multiplicity,
        nprocs=nprocs,
        block=block
    )
    
    return runner.run_calculation(input_file)