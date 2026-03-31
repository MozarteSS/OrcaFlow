"""
Utilitários para o projeto ORCA Processor
"""
import os
import json
from datetime import datetime
from typing import Dict, List, Any
from rdkit import Chem

def create_project_directories():
    """Cria estrutura de diretórios do projeto"""
    directories = ['results', 'examples', 'tests', 'docs']
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"Diretório criado: {directory}")

def save_results_json(results: Dict, filename: str):
    """Salva resultados em formato JSON"""
    output_path = f"results/{filename}"
    
    # Converter objetos não serializáveis
    clean_results = {}
    for key, value in results.items():
        if isinstance(value, (str, int, float, bool, list, dict, type(None))):
            clean_results[key] = value
        else:
            clean_results[key] = str(value)
    
    # Adicionar timestamp
    clean_results['timestamp'] = datetime.now().isoformat()
    
    with open(output_path, 'w') as f:
        json.dump(clean_results, f, indent=2)
    
    print(f"Resultados salvos: {output_path}")

def format_energy(energy: float, unit: str = "hartree") -> str:
    """Formata energia para exibição"""
    if unit.lower() == "hartree":
        return f"{energy:.8f} Hartrees"
    elif unit.lower() == "kcal/mol":
        return f"{energy * 627.5:.2f} kcal/mol"
    elif unit.lower() == "kj/mol":
        return f"{energy * 2625.5:.2f} kJ/mol"
    else:
        return f"{energy:.8f} {unit}"

def print_geometry(geometry: List, title: str = "Geometria"):
    """Imprime geometria formatada"""
    print(f"\n{title}:")
    print("   Átomo      X            Y            Z")
    print("   " + "-"*40)
    
    for atom, x, y, z in geometry:
        print(f"   {atom:<6} {x:10.6f} {y:10.6f} {z:10.6f}")

def compare_calculations(calc1: Dict, calc2: Dict) -> Dict:
    """Compara dois cálculos"""
    comparison = {}
    
    # Comparar energias
    if calc1.get('energy') and calc2.get('energy'):
        energy_diff = abs(calc1['energy'] - calc2['energy'])
        comparison['energy_difference'] = energy_diff
        comparison['energy_agreement'] = energy_diff < 1e-6
    
    # Comparar tempos
    time1 = calc1.get('time', {}).get('total_seconds')
    time2 = calc2.get('time', {}).get('total_seconds')
    
    if time1 and time2:
        speedup = time1 / time2 if time2 > 0 else 0
        comparison['speedup'] = speedup
        comparison['time1'] = time1
        comparison['time2'] = time2
    
    # Comparar status
    comparison['both_successful'] = (
        calc1.get('status') == 'SUCCESS' and 
        calc2.get('status') == 'SUCCESS'
    )
    
    return comparison


from typing import List, Tuple
def read_xyz_file(file_path: str) -> List[Tuple[str, float, float, float]]:
    """
    Lê um arquivo no formato .xyz e retorna a geometria como uma lista de tuplas.
    Args:
        file_path: O caminho para o arquivo .xyz.
    Returns:
        Uma lista de tuplas, onde cada tupla contém o símbolo do átomo e suas
        coordenadas (x, y, z).
    """
    coordinates = [] 
    try:
        with open(file_path, 'r') as f:
            # Pular as duas primeiras linhas (número de átomos e comentário)
            lines = f.readlines()[2:]           
            for line in lines:
                parts = line.split()
                if len(parts) == 4:
                    atom = parts[0]
                    x = float(parts[1])
                    y = float(parts[2])
                    z = float(parts[3])
                    coordinates.append((atom, x, y, z))
    except FileNotFoundError:
        print(f"Erro: O arquivo '{file_path}' não foi encontrado.")
        return None
    return coordinates


def convert_sdf_to_xyz_rdkit(input_sdf, output_xyz):
    """
    Converte um arquivo SDF para o formato XYZ usando a RDKit,
    incluindo todos os átomos de hidrogênio.
    """
    # Cria um iterador para ler as moléculas do arquivo SDF
    # O argumento removeHs=False garante que os hidrogênios sejam mantidos
    suppl = Chem.SDMolSupplier(input_sdf, removeHs=False)

    # Abre o arquivo de saída
    with open(output_xyz, 'w') as f_out:
        # Itera sobre cada molécula no arquivo SDF
        for mol in suppl:
            if mol is not None:
                # Adiciona explicitamente os hidrogênios à molécula
                mol = Chem.AddHs(mol)

                num_atoms = mol.GetNumAtoms()

                xyz_lines = [
                    f"{num_atoms}",
                    "RDKit converted structure\n"
                ]

                for atom in mol.GetAtoms():
                    pos = mol.GetConformer().GetAtomPosition(atom.GetIdx())
                    atom_symbol = atom.GetSymbol()
                    xyz_lines.append(f"{atom_symbol}  {pos.x: .4f}  {pos.y: .4f}  {pos.z: .4f}")

                f_out.write('\n'.join(xyz_lines))
                f_out.write('\n\n')  # Adiciona uma linha em branco entre as moléculas


# Dados moleculares comuns
MOLECULES = {
    'water': [
        ('O',  0.0000, 0.0000,  0.1170),
        ('H',  0.7570, 0.0000, -0.4680),
        ('H', -0.7570, 0.0000, -0.4680),
    ],
    'methane': [
        ('C',  0.0000,  0.0000,  0.0000),
        ('H',  1.0900,  0.0000,  0.0000),
        ('H', -0.3633,  1.0281,  0.0000),
        ('H', -0.3633, -0.5140,  0.8906),
        ('H', -0.3633, -0.5140, -0.8906),
    ],
    'ammonia': [
        ('N',  0.0000,  0.0000,  0.1000),
        ('H',  0.0000,  0.9377, -0.2333),
        ('H',  0.8121, -0.4689, -0.2333),
        ('H', -0.8121, -0.4689, -0.2333),
    ]
}
