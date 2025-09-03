import pandas as pd
import random
from datetime import datetime, timedelta
import openpyxl

class GeradorPedidos:
    def __init__(self, arquivo_excel='automacao_tcc.xlsx'):
        self.arquivo = arquivo_excel
        self.compradores = [
            'João Silva', 'Maria Santos', 'Pedro Oliveira', 'Ana Costa', 
            'Carlos Lima', 'Fernanda Rocha', 'Roberto Alves', 'Julia Ferreira',
            'Marcos Pereira', 'Lucia Barbosa', 'Ricardo Souza', 'Camila Torres'
        ]
        
    def carregar_produtos(self):
        """Carrega produtos da planilha"""
        df_produtos = pd.read_excel(self.arquivo, sheet_name='Produtos')
        return df_produtos
    
    def gerar_pedido(self):
        """Gera um pedido randômico"""
        df_produtos = self.carregar_produtos()
        
        # Seleciona produto randômico
        produto_idx = random.randint(0, len(df_produtos) - 1)
        produto = df_produtos.iloc[produto_idx]
        
        # Gera dados randômicos
        nome_comprador = random.choice(self.compradores)
        quantidade = random.randint(1, 10)
        
        # Datas randômicas
        data_pedido = datetime.now() - timedelta(days=random.randint(0, 30))
        data_envio = data_pedido + timedelta(days=random.randint(1, 15))
        
        # ID único
        id_pedido = f"PED{random.randint(10000, 99999)}"
        
        # Valor calculado
        valor_total = quantidade * produto['Preço de Venda']
        
        pedido = {
            'Nome Comprador': nome_comprador,
            'Produto': produto['Nome Produto'],
            'Qtd': quantidade,
            'Data do Pedido': data_pedido.strftime('%Y-%m-%d'),
            'Data de Envio': data_envio.strftime('%Y-%m-%d'),
            'Id Pedido': id_pedido,
            'Valor': valor_total
        }
        
        return pedido
    
    def adicionar_pedido_planilha(self, pedido):
        """Adiciona pedido à aba Solicitações"""
        # Carrega planilha existente
        with pd.ExcelWriter(self.arquivo, mode='a', if_sheet_exists='overlay', engine='openpyxl') as writer:
            df_solicitacoes = pd.read_excel(self.arquivo, sheet_name='Solicitações')
            
            # Adiciona novo pedido
            novo_pedido = pd.DataFrame([pedido])
            df_atualizado = pd.concat([df_solicitacoes, novo_pedido], ignore_index=True)
            
            # Salva de volta
            df_atualizado.to_excel(writer, sheet_name='Solicitações', index=False)
    
    def gerar_multiplos_pedidos(self, quantidade=1):
        """Gera múltiplos pedidos"""
        for _ in range(quantidade):
            pedido = self.gerar_pedido()
            self.adicionar_pedido_planilha(pedido)
            print(f"Pedido gerado: {pedido['Id Pedido']} - {pedido['Produto']} - Qtd: {pedido['Qtd']}")
