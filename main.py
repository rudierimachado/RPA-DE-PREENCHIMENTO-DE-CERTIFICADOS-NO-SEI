import logging
import time
import sys
import os
import signal
import ctypes
import pandas as pd
import json
import re
import shutil
from datetime import datetime
from config import Config

from tarefa0 import tarefa0  # Seleção automática da coluna
from tarefa1 import tarefa1  # Login
from tarefa2 import tarefa2  # Navegação
from tarefa3 import tarefa3  # Preenchimento campos iniciais
from tarefa4 import tarefa4  # Processamento campos adicionais
from tarefa5 import tarefa5  # Pressionar Tab e Espaço
from tarefa6 import tarefa6  # Ação adicional: clicar, tab, digitar, seta e enter

# Configuração do logger com formatação clara
log_dir = "logs"
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

log_file = os.path.join(log_dir, f"robo_sei_{time.strftime('%Y%m%d_%H%M%S')}.log")

# Configuração do formatador de log
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

# Configuração do handler de arquivo
file_handler = logging.FileHandler(log_file, encoding='utf-8')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

# Configuração do handler de console (stdout)
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

# Configuração do logger principal
logger = logging.getLogger("")
logger.setLevel(logging.INFO)
logger.addHandler(file_handler)
logger.addHandler(console_handler)

# Arquivo para registrar as abas a serem processadas
CONTROLE_ABAS_FILE = "controle_abas.txt"

# --- MODIFICAÇÃO 1: Definir o diretório de execução e inicializar EXCEL_FILES ---
TARGET_EXECUTION_DIRECTORY = Config.TARGET_EXECUTION_DIRECTORY
EXCEL_FILES = [] # Será populado dinamicamente

# --- MODIFICAÇÃO 2: Função para obter arquivos Excel do diretório ---
def get_excel_files_from_directory(directory_path):
    """
    Lista todos os arquivos Excel (.xlsx, .xls) em um diretório.
    Retorna uma lista de caminhos completos para os arquivos Excel.
    """
    found_files = []
    if not os.path.exists(directory_path):
        logger.error(f"Diretório de execução não encontrado: {directory_path}")
        print(f"ERRO: Diretório de execução não encontrado: {directory_path}")
        return found_files

    try:
        for item in os.listdir(directory_path):
            if item.lower().endswith(('.xlsx', '.xls')):
                full_path = os.path.join(directory_path, item)
                found_files.append(full_path)
        logger.info(f"Arquivos Excel encontrados em '{directory_path}': {len(found_files)}")
        if not found_files:
            logger.warning(f"Nenhum arquivo Excel encontrado em '{directory_path}'.")
            print(f"AVISO: Nenhum arquivo Excel encontrado em '{directory_path}'.")
        else:
            for f_path in found_files:
                 logger.info(f" - Encontrado: {f_path}")
    except Exception as e:
        logger.error(f"Erro ao listar arquivos do diretório '{directory_path}': {str(e)}")
        print(f"ERRO ao listar arquivos do diretório '{directory_path}': {str(e)}")
    return found_files

def corrigir_arquivo_controle():
    """
    Corrige o formato do arquivo de controle, garantindo que todas as linhas tenham o formato correto.
    """
    try:
        if not os.path.exists(CONTROLE_ABAS_FILE):
            return False
            
        with open(CONTROLE_ABAS_FILE, "r", encoding="utf-8") as f:
            linhas = f.readlines()
            
        with open(CONTROLE_ABAS_FILE, "w", encoding="utf-8") as f:
            for linha in linhas:
                if linha.strip() and not linha.startswith("#"):
                    partes = linha.strip().split("\t")
                    
                    if len(partes) == 1:
                        partes = re.split(r'\s{2,}', linha.strip())
                    
                    if len(partes) == 2:
                        ultima_parte = partes[1]
                        match = re.search(r'([A-Za-z0-9.\s-]+)\s+([A-Z]+)', ultima_parte) # Ajustado para nomes de aba com espaços e hífens
                        if match:
                            partes = [partes[0], match.group(1).strip(), match.group(2).strip()]
                        else:
                            if re.match(r'^[A-Za-z0-9.\s-]+$', ultima_parte.strip()): # Ajustado para nomes de aba com espaços e hífens
                                partes = [partes[0], ultima_parte.strip(), "PENDENTE"]
                                logger.info(f"Corrigindo linha incompleta: adicionando status PENDENTE a {partes[0]} - {partes[1]}")
                    
                    if len(partes) >= 3:
                        f.write(f"{partes[0].strip()}\t{partes[1].strip()}\t{partes[2].strip()}\n")
                    else:
                        f.write(linha)
                else:
                    f.write(linha)
                    
        logger.info("Arquivo de controle corrigido com sucesso")
        return True
    except Exception as e:
        logger.error(f"Erro ao corrigir arquivo de controle: {str(e)}")
        return False

def depurar_arquivo_controle():
    """
    Função para debugging: mostra o conteúdo completo do arquivo de controle
    """
    try:
        if not os.path.exists(CONTROLE_ABAS_FILE):
            logger.info("Arquivo de controle não existe.")
            return
            
        logger.info("=== CONTEÚDO DO ARQUIVO DE CONTROLE ===")
        with open(CONTROLE_ABAS_FILE, "r", encoding="utf-8") as f:
            linhas = f.readlines()
            
        for i, linha in enumerate(linhas):
            if linha.strip():
                logger.info(f"Linha {i+1}: '{linha.strip()}'")
                
                if not linha.startswith("#"):
                    parts = linha.strip().split("\t")
                    if len(parts) >= 3:
                        logger.info(f"  - Arquivo: '{parts[0]}'")
                        logger.info(f"  - Aba: '{parts[1]}'")
                        logger.info(f"  - Status: '{parts[2]}'")
                    else:
                        logger.info(f"  - Formato inválido: {len(parts)} partes")
        logger.info("=== FIM DO CONTEÚDO ===")
    except Exception as e:
        logger.error(f"Erro ao depurar arquivo de controle: {str(e)}")

def obter_proxima_aba_pendente():
    """
    Obtém a próxima aba pendente para processamento.
    Retorna uma tupla (caminho_completo, nome_arquivo, nome_aba) ou (None, None, None) se não há mais abas pendentes.
    """
    global EXCEL_FILES # Necessário para acessar a lista populada dinamicamente
    try:
        if not os.path.exists(CONTROLE_ABAS_FILE):
            logger.error(f"Arquivo de controle não encontrado: {CONTROLE_ABAS_FILE}")
            return None, None, None
        
        corrigir_arquivo_controle()
        depurar_arquivo_controle()
        
        with open(CONTROLE_ABAS_FILE, "r", encoding="utf-8") as f:
            linhas = f.readlines()
            
        logger.info("Procurando próxima aba com status PENDENTE...")
            
        for i, linha in enumerate(linhas):
            if not linha.strip() or linha.startswith("#"):
                continue
            
            parts = linha.strip().split("\t")
            
            if len(parts) >= 3:
                file_name_from_control = parts[0].strip()
                sheet_name = parts[1].strip()
                status = parts[2].strip().upper()
                
                logger.info(f"Linha {i+1}: Verificando aba: {file_name_from_control} | {sheet_name} | {status}")
                
                if status == "PENDENTE":
                    for excel_path in EXCEL_FILES: # Itera sobre a lista dinâmica
                        if os.path.basename(excel_path) == file_name_from_control:
                            logger.info(f"SELECIONADA: Próxima aba pendente: {file_name_from_control} | {sheet_name}")
                            return excel_path, file_name_from_control, sheet_name
            # O tratamento para len(parts) == 2 já está coberto por corrigir_arquivo_controle,
            # que adiciona PENDENTE. Se ainda assim uma linha com 2 partes chegar aqui e for PENDENTE,
            # a lógica acima a pegará.
        
        logger.info("Não foram encontradas abas pendentes.")
        return None, None, None
    except Exception as e:
        logger.error(f"Erro ao obter próxima aba pendente: {str(e)}")
        return None, None, None

def marcar_aba_como_processada(file_name, sheet_name, status="OK"):
    """
    Marca uma aba específica como processada no arquivo de controle.
    """
    try:
        status = status.upper()
        
        with open(CONTROLE_ABAS_FILE, "r", encoding="utf-8") as f:
            linhas = f.readlines()
        
        with open(CONTROLE_ABAS_FILE, "w", encoding="utf-8") as f:
            aba_encontrada = False
            
            for linha in linhas:
                if not linha.strip() or linha.startswith("#"):
                    f.write(linha)
                    continue
                
                parts = linha.strip().split("\t")
                
                # Compara nome do arquivo e nome da aba (case-sensitive para nome do arquivo, mas sheet_name já é .strip())
                if len(parts) >= 3 and parts[0].strip() == file_name and parts[1].strip() == sheet_name:
                    f.write(f"{file_name}\t{sheet_name}\t{status}\n")
                    aba_encontrada = True
                    logger.info(f"Aba '{sheet_name}' do arquivo '{file_name}' marcada como '{status}'")
                else:
                    f.write(linha)
            
            if not aba_encontrada:
                logger.warning(f"Aba '{sheet_name}' do arquivo '{file_name}' não encontrada no arquivo de controle para marcar status.")
        
        return True
    except Exception as e:
        logger.error(f"Erro ao marcar aba como processada: {str(e)}")
        return False

def mover_controle_para_concluidos():
    """
    Recorta o arquivo controle_abas.txt para a pasta local 'concluidos',
    adicionando data e hora ao nome para criar um histórico.
    """
    try:
        if not os.path.exists(CONTROLE_ABAS_FILE):
            logger.error("Arquivo de controle não encontrado para mover.")
            return False
            
        # Define o nome da pasta de destino local
        pasta_destino = "concluidos"
        
        # Cria a pasta 'concluidos' se ela não existir
        if not os.path.exists(pasta_destino):
            logger.warning(f"Pasta de destino não encontrada: {pasta_destino}. Criando...")
            print(f"AVISO: Pasta de destino não encontrada: {pasta_destino}. Criando...")
            try:
                os.makedirs(pasta_destino)
                logger.info(f"Pasta de destino criada: {pasta_destino}")
            except Exception as e:
                logger.error(f"Não foi possível criar a pasta de destino: {str(e)}")
                return False
        
        # Define o novo nome do arquivo com timestamp para não sobrescrever execuções anteriores
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome_arquivo_destino = f"controle_{timestamp}.txt"
        caminho_completo_destino = os.path.join(pasta_destino, nome_arquivo_destino)
        
        # Move (recorta) o arquivo
        shutil.move(CONTROLE_ABAS_FILE, caminho_completo_destino)
        
        logger.info(f"Arquivo de controle recortado e movido para: {caminho_completo_destino}")
        print(f"Arquivo de controle recortado e movido para: {caminho_completo_destino}")
        return True
    except Exception as e:
        logger.error(f"Erro ao mover arquivo de controle para '{pasta_destino}': {str(e)}")
        print(f"ERRO ao mover arquivo de controle: {str(e)}")
        return False

def signal_handler(sig, frame):
    print("\n\nScript interrompido pelo usuário.")
    logging.warning("Script interrompido pelo usuário.")
    sys.exit(1)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

def verificar_existe_aba(excel_path, sheet_name):
    """
    Verifica se a aba especificada existe no arquivo Excel.
    Trata casos onde o nome da aba tem espaços extras no início ou final.
    Retorna True se a aba existir, False caso contrário.
    """
    try:
        excel = pd.ExcelFile(excel_path)
        
        if sheet_name in excel.sheet_names:
            logger.info(f"Aba '{sheet_name}' encontrada no arquivo '{excel_path}'")
            return True
            
        for aba in excel.sheet_names:
            if aba.strip() == sheet_name.strip():
                logger.info(f"Aba '{sheet_name}' encontrada como '{aba}' (com espaços) no arquivo '{excel_path}'")
                return True
                
        logger.error(f"Aba '{sheet_name}' não encontrada no arquivo '{excel_path}'")
        logger.info(f"Abas disponíveis: {excel.sheet_names}")
        return False
    except Exception as e:
        logger.error(f"Erro ao verificar existência da aba '{sheet_name}' em '{excel_path}': {str(e)}")
        return False

def process_single_sheet(excel_path, file_name, sheet_name):
    """
    Processa uma única aba de um arquivo Excel.
    """
    try:
        excel = pd.ExcelFile(excel_path)
        aba_encontrada = False
        nome_exato_aba = sheet_name
        
        if sheet_name in excel.sheet_names:
            aba_encontrada = True
        else:
            for aba_no_arquivo in excel.sheet_names:
                if aba_no_arquivo.strip() == sheet_name.strip():
                    nome_exato_aba = aba_no_arquivo 
                    aba_encontrada = True
                    logger.info(f"Usando nome exato da aba: '{aba_no_arquivo}' em vez de '{sheet_name}' para o arquivo '{file_name}'")
                    break
        
        if not aba_encontrada:
            msg_erro = f"Aba '{sheet_name}' não encontrada no arquivo '{file_name}'. Abas disponíveis: {excel.sheet_names}"
            logger.error(msg_erro)
            return False, msg_erro
            
    except Exception as e:
        logger.error(f"Erro ao verificar existência da aba '{sheet_name}' em '{excel_path}': {str(e)}")
        return False, f"Erro ao verificar aba: {str(e)}"
    
    try:
        with open("caminho_planilha.json", "r+", encoding="utf-8") as f:
            config = json.load(f)
            config["excel_path"] = excel_path
            config["sheet_name"] = nome_exato_aba 
            f.seek(0)
            json.dump(config, f, ensure_ascii=False, indent=2)
            f.truncate()
        logger.info(f"Arquivo de configuração atualizado: excel_path={excel_path}, sheet_name={nome_exato_aba}")
        print(f"Configurado para processar aba '{nome_exato_aba}' do arquivo '{file_name}'")
    except Exception as e:
        logger.error(f"Erro ao modificar arquivo de configuração: {str(e)}")
        return False, "Falha ao atualizar arquivo de configuração"
    
    driver = None
    
    try:
        print("\n--- Iniciando Tarefa 0: Seleção automática da coluna ---")
        coluna_selecionada = tarefa0()
        logging.info(f"✓ Tarefa 0 concluída: Coluna {coluna_selecionada+1} selecionada (índice {coluna_selecionada})")
        print(f"✓ Tarefa 0 concluída: Coluna {coluna_selecionada+1} selecionada")
        
        print("\n--- Iniciando Tarefa 1: Login no sistema ---")
        driver = tarefa1()
        logging.info("✓ Tarefa 1 concluída: Login realizado com sucesso")
        print("✓ Tarefa 1 concluída: Login realizado com sucesso")
        
        print("\n--- Iniciando Tarefa 2: Navegação no sistema ---")
        tarefa2(driver)
        logging.info("✓ Tarefa 2 concluída: Navegação realizada com sucesso")
        print("✓ Tarefa 2 concluída: Navegação realizada com sucesso")
        
        print("\n--- Iniciando Tarefa 3: Preenchimento dos campos iniciais ---")
        if not tarefa3(driver, coluna_selecionada):
            logging.error("✗ Tarefa 3 falhou: Erro nos campos iniciais")
            print("✗ Tarefa 3 falhou: Erro nos campos iniciais")
            return False, "Falha na Tarefa 3"
        logging.info("✓ Tarefa 3 concluída: Campos iniciais preenchidos com sucesso")
        print("✓ Tarefa 3 concluída: Campos iniciais preenchidos com sucesso")
        
        print("\n--- Iniciando Tarefa 4: Processamento dos campos adicionais ---")
        if not tarefa4(driver, coluna_selecionada):
            logging.error("✗ Tarefa 4 falhou: Erro nos campos adicionais")
            print("✗ Tarefa 4 falhou: Erro nos campos adicionais")
            return False, "Falha na Tarefa 4"
        logging.info("✓ Tarefa 4 concluída: Campos adicionais processados com sucesso")
        print("✓ Tarefa 4 concluída: Campos adicionais processados com sucesso")
        
        print("\n--- Iniciando Tarefa 5: Seleção de arquivos ---")
        if not tarefa5(driver):
            logging.error("✗ Tarefa 5 falhou: Erro ao selecionar arquivos")
            print("✗ Tarefa 5 falhou: Erro ao selecionar arquivos")
            return False, "Falha na Tarefa 5"
        logging.info("✓ Tarefa 5 concluída: Arquivos selecionados com sucesso")
        print("✓ Tarefa 5 concluída: Arquivos selecionados com sucesso")

        print("\n--- Iniciando Tarefa 6: Ação adicional ---")
        if not tarefa6(driver):
            logging.error("✗ Tarefa 6 falhou: Erro ao executar tarefa 6")
            print("✗ Tarefa 6 falhou: Erro ao executar tarefa 6")
            return False, "Falha na Tarefa 6"
        logging.info("✓ Tarefa 6 concluída com sucesso")
        print("✓ Tarefa 6 concluída com sucesso")
        
        return True, ""
        
    except Exception as e:
        logging.error(f"ERRO DURANTE A EXECUÇÃO DA ABA '{sheet_name}' DO ARQUIVO '{file_name}': {str(e)}", exc_info=True)
        print(f"\nERRO: {str(e)}")
        return False, str(e)
    finally:
        try:
            if driver:
                driver.quit()
                logging.info("Navegador fechado com sucesso")
                print("Navegador fechado com sucesso")
        except Exception as e:
            logging.error(f"Erro ao fechar o navegador: {str(e)}")
            print(f"Erro ao fechar o navegador: {str(e)}")

def get_valid_sheets(excel_path):
    """
    Obtém a lista de abas válidas do arquivo Excel.
    """
    try:
        excel = pd.ExcelFile(excel_path)
        all_sheets = excel.sheet_names
        
        valid_sheets = []
        for sheet in all_sheets:
            if (not re.search(r'Planilha\d+', sheet, re.IGNORECASE) and 
                not re.search(r'base', sheet, re.IGNORECASE)):
                valid_sheets.append(sheet.strip()) # Garante que nomes de aba não tenham espaços extras
        
        logger.info(f"Abas válidas encontradas em {os.path.basename(excel_path)}: {len(valid_sheets)} ({', '.join(valid_sheets)})")
        return valid_sheets
    except Exception as e:
        logger.error(f"Erro ao obter abas do arquivo Excel {excel_path}: {str(e)}")
        return []

def gerar_arquivo_controle():
    """
    Gera um arquivo de controle com todas as abas a serem processadas.
    """
    global EXCEL_FILES # Necessário para acessar a lista populada dinamicamente
    try:
        todas_abas_para_controle = []
        if not EXCEL_FILES:
            logger.warning("Nenhum arquivo Excel foi encontrado para gerar o arquivo de controle.")
            # Ainda assim, cria o arquivo de controle, mas estará vazio ou só com cabeçalho.
        
        for excel_file_path in EXCEL_FILES: # Itera sobre a lista dinâmica
            file_name = os.path.basename(excel_file_path)
            valid_sheets = get_valid_sheets(excel_file_path)
            
            for sheet in valid_sheets:
                todas_abas_para_controle.append((file_name, sheet))
        
        logger.info(f"Total de abas válidas encontradas nos arquivos Excel: {len(todas_abas_para_controle)}")
        print(f"Total de abas válidas encontradas para controle: {len(todas_abas_para_controle)}")
        
        with open(CONTROLE_ABAS_FILE, "w", encoding="utf-8") as f:
            f.write(f"# CONTROLE DE ABAS A PROCESSAR - Gerado em {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("# Formato: ARQUIVO\tABA\tSTATUS\n")
            f.write("# STATUS: PENDENTE, OK (concluído), ERRO (falha)\n\n")
            
            for file_name, sheet in todas_abas_para_controle:
                f.write(f"{file_name}\t{sheet}\tPENDENTE\n")
        
        logger.info(f"Arquivo de controle gerado: {CONTROLE_ABAS_FILE}")
        print(f"Arquivo de controle gerado: {CONTROLE_ABAS_FILE}")
        return True
    except Exception as e:
        logger.error(f"Erro ao gerar arquivo de controle: {str(e)}")
        return False

def main():
    global EXCEL_FILES # Indicar que vamos modificar a variável global
    print("\n" + "="*50)
    print("ROBÔ DE AUTOMAÇÃO SEI - INICIANDO PROCESSAMENTO MÚLTIPLO")
    print("="*50 + "\n")
    
    logging.info("=== INÍCIO DA EXECUÇÃO DO SCRIPT PRINCIPAL - PROCESSAMENTO MÚLTIPLO ===")
    
    # --- MODIFICAÇÃO 3: Popular EXCEL_FILES dinamicamente ---
    logger.info(f"Buscando arquivos Excel no diretório: {TARGET_EXECUTION_DIRECTORY}")
    EXCEL_FILES = get_excel_files_from_directory(TARGET_EXECUTION_DIRECTORY)

    if not EXCEL_FILES:
        logger.error(f"Nenhum arquivo Excel encontrado em {TARGET_EXECUTION_DIRECTORY}. Encerrando.")
        print(f"ERRO: Nenhum arquivo Excel encontrado em {TARGET_EXECUTION_DIRECTORY}. Encerrando.")
        return # Encerra se nenhum arquivo Excel for encontrado para processar
    
    # --- MODIFICAÇÃO PARA SEMPRE CRIAR UM NOVO ARQUIVO DE CONTROLE ---

    # Se o arquivo de controle já existe de uma execução anterior, remova-o.
    if os.path.exists(CONTROLE_ABAS_FILE):
        logger.warning(f"Arquivo de controle existente '{CONTROLE_ABAS_FILE}' encontrado. Removendo para iniciar um novo processamento.")
        try:
            os.remove(CONTROLE_ABAS_FILE)
            logger.info("Arquivo de controle antigo removido com sucesso.")
        except Exception as e:
            logger.error(f"Não foi possível remover o arquivo de controle antigo: {str(e)}")
            print(f"ERRO CRÍTICO: Não foi possível remover o arquivo de controle antigo. Encerrando.")
            return

    # Gera um novo arquivo de controle com base nos arquivos Excel encontrados.
    logger.info(f"Gerando novo arquivo de controle: {CONTROLE_ABAS_FILE}")
    print(f"Gerando novo arquivo de controle...")
    if not gerar_arquivo_controle(): # Usará a EXCEL_FILES populada dinamicamente
        logger.error("Falha ao gerar arquivo de controle. Encerrando.")
        print("ERRO: Falha ao gerar arquivo de controle. Encerrando.")
        return

    depurar_arquivo_controle()
    
    while True:
        excel_path, file_name, sheet_name = obter_proxima_aba_pendente()
        
        if not excel_path: # Isso significa que file_name e sheet_name também são None
            logging.info("Não há mais abas pendentes para processar. Finalizando.")
            print("\nNão há mais abas pendentes para processar. Finalizando.")
            break
        
        logging.info(f"=== PROCESSANDO: Arquivo: {file_name}, Aba: {sheet_name} ===")
        print(f"\n=== PROCESSANDO: Arquivo: {file_name}, Aba: {sheet_name} ===\n")
        
        sucesso, mensagem = process_single_sheet(excel_path, file_name, sheet_name)
        
        status = "OK" if sucesso else "ERRO"
        if not marcar_aba_como_processada(file_name, sheet_name, status):
             logger.error(f"Falha CRÍTICA ao marcar aba {file_name} - {sheet_name} como {status}. Verifique o arquivo de controle.")

        if sucesso:
            try:
                coluna_file = "coluna.txt"
                if os.path.exists(coluna_file):
                    with open(coluna_file, "r") as f:
                        coluna_valor = int(f.read().strip())
                    
                    with open(coluna_file, "w") as f:
                        f.write(str(coluna_valor + 1))
                    logging.info(f"Arquivo coluna.txt atualizado de {coluna_valor} para {coluna_valor + 1}")
            except Exception as e:
                logging.error(f"Erro ao atualizar arquivo coluna.txt: {str(e)}")
        
        print(f"Aguardando 5 segundos antes de iniciar a próxima aba...")
        time.sleep(5)
    
    if os.path.exists(CONTROLE_ABAS_FILE):
        # Verifica se o arquivo de controle ainda existe (pode ter sido movido em execuções anteriores se vazio)
        # e se tem conteúdo processável (não apenas comentários ou linhas vazias)
        tem_conteudo_processavel = False
        try:
            with open(CONTROLE_ABAS_FILE, "r", encoding="utf-8") as f_check:
                for line_check in f_check:
                    if line_check.strip() and not line_check.startswith("#"):
                        tem_conteudo_processavel = True
                        break
            if tem_conteudo_processavel:
                 mover_controle_para_concluidos()
            else:
                logger.info("Arquivo de controle está vazio ou contém apenas comentários. Não será movido.")
                print("Arquivo de controle está vazio ou contém apenas comentários. Não será movido.")
        except Exception as e:
            logger.error(f"Erro ao verificar conteúdo do arquivo de controle antes de mover: {str(e)}")


    print("\n" + "="*50)
    print(f"PROCESSAMENTO COMPLETO! Verifique os logs e o arquivo de controle na pasta 'concluidos'.")
    print(f"Log principal: {log_file}")
    print("="*50 + "\n")
    logging.info(f"=== FIM DA EXECUÇÃO DO SCRIPT PRINCIPAL ===")
    
if __name__ == "__main__":
    # Garante que o arquivo caminho_planilha.json exista com uma estrutura básica
    # Se não existir, cria um com valores padrão.
    if not os.path.exists("caminho_planilha.json"):
        try:
            with open("caminho_planilha.json", "w", encoding="utf-8") as f_json:
                json.dump({"excel_path": "", "sheet_name": ""}, f_json, indent=2)
            logger.info("Arquivo caminho_planilha.json criado com valores padrão.")
        except Exception as e:
            logger.error(f"Não foi possível criar o arquivo caminho_planilha.json: {e}")
            print(f"ERRO CRÍTICO: Não foi possível criar o arquivo caminho_planilha.json. O robô não pode continuar.")
            sys.exit(1) # Encerra se não puder criar este arquivo essencial

    main()