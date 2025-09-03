import pandas as pd
import random
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk, messagebox

class SistemaGerenciamento:
    def __init__(self, arquivo_excel='automacao_tcc.xlsx'):
        self.arquivo = arquivo_excel
        self.maquinas = ['Máquina A', 'Máquina B', 'Máquina C', 'Máquina D']
        self.operadores = ['José Silva', 'Maria Oliveira', 'Carlos Santos', 'Ana Costa']
        
    def carregar_dados(self):
        """Carrega dados das abas"""
        self.df_solicitacoes = pd.read_excel(self.arquivo, sheet_name='Solicitações')
        self.df_produtos = pd.read_excel(self.arquivo, sheet_name='Produtos')
        self.df_producao = pd.read_excel(self.arquivo, sheet_name='Produção')
        
    def identificar_novos_pedidos(self):
        """Identifica pedidos que ainda não estão em produção"""
        self.carregar_dados()
        
        # Pedidos já em produção
        ids_em_producao = set(self.df_producao['Id Pedido'].dropna())
        
        # Novos pedidos
        novos_pedidos = self.df_solicitacoes[~self.df_solicitacoes['Id Pedido'].isin(ids_em_producao)]
        
        return novos_pedidos
    
    def obter_dados_produto(self, nome_produto):
        """Obtém dados do produto"""
        produto = self.df_produtos[self.df_produtos['Nome Produto'] == nome_produto].iloc[0]
        return produto
    
    def criar_item_producao(self, pedido, maquina, operador):
        """Cria item para aba produção"""
        produto = self.obter_dados_produto(pedido['Produto'])
        
        # Gera dados randômicos
        id_producao = f"PROD{random.randint(10000, 99999)}"
        data_inicio = datetime.now() + timedelta(days=random.randint(0, 5))
        data_termino = data_inicio + timedelta(days=random.randint(1, 10))
        status = random.choice(['Pendente', 'Em Andamento', 'Concluído'])
        prioridade = random.choice(['Baixa', 'Média', 'Alta'])
        
        # Cálculos
        tempo_estimado = pedido['Qtd'] * 2  # 2 horas por item (exemplo)
        custo_estimado = pedido['Qtd'] * produto['Custo de Fabricação']
        
        item_producao = {
            'Id Produção': id_producao,
            'Id Produto': produto['Id Produto'],
            'Id Pedido': pedido['Id Pedido'],
            'Quantidade': pedido['Qtd'],
            'Máquina': maquina,
            'Operador': operador,
            'Data de Início': data_inicio.strftime('%Y-%m-%d'),
            'Data de Término': data_termino.strftime('%Y-%m-%d'),
            'Status': status,
            'Tempo Estimado (horas)': tempo_estimado,
            'Custo Estimado (R$)': custo_estimado,
            'Prioridade': prioridade
        }
        
        return item_producao
    
    def adicionar_item_producao(self, item):
        """Adiciona item à aba Produção"""
        with pd.ExcelWriter(self.arquivo, mode='a', if_sheet_exists='overlay', engine='openpyxl') as writer:
            df_producao_atual = pd.read_excel(self.arquivo, sheet_name='Produção')
            
            novo_item = pd.DataFrame([item])
            df_atualizado = pd.concat([df_producao_atual, novo_item], ignore_index=True)
            
            df_atualizado.to_excel(writer, sheet_name='Produção', index=False)
