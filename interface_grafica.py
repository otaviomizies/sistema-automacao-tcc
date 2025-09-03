import tkinter as tk
from tkinter import ttk, messagebox
from sistema_gerenciamento import SistemaGerenciamento
from gerador_pedidos import GeradorPedidos

class InterfaceGrafica:
    def __init__(self):
        self.sistema = SistemaGerenciamento()
        self.gerador = GeradorPedidos()
        
        # Janela principal
        self.root = tk.Tk()
        self.root.title("Sistema de Gerenciamento de Produção - Marcenaria")
        self.root.geometry("800x600")
        
        self.criar_interface()
        
    def criar_interface(self):
        # Notebook para abas
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Aba 1: Gerar Pedidos
        self.frame_pedidos = ttk.Frame(notebook)
        notebook.add(self.frame_pedidos, text="Gerar Pedidos")
        self.criar_aba_pedidos()
        
        # Aba 2: Gerenciar Produção
        self.frame_producao = ttk.Frame(notebook)
        notebook.add(self.frame_producao, text="Gerenciar Produção")
        self.criar_aba_producao()
        
    def criar_aba_pedidos(self):
        # Frame principal
        frame_principal = ttk.LabelFrame(self.frame_pedidos, text="Gerador de Pedidos")
        frame_principal.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Entrada para quantidade
        frame_entrada = ttk.Frame(frame_principal)
        frame_entrada.pack(pady=10)
        
        ttk.Label(frame_entrada, text="Quantidade de pedidos:").pack(side='left', padx=5)
        self.entrada_qtd = ttk.Entry(frame_entrada, width=10)
        self.entrada_qtd.insert(0, "1")
        self.entrada_qtd.pack(side='left', padx=5)
        
        # Botão gerar
        ttk.Button(frame_entrada, text="Gerar Pedidos", 
                  command=self.gerar_pedidos).pack(side='left', padx=10)
        
        # Área de log
        self.texto_log = tk.Text(frame_principal, height=15, width=70)
        self.texto_log.pack(pady=10)
        
        # Scrollbar para o log
        scrollbar = ttk.Scrollbar(frame_principal, command=self.texto_log.yview)
        scrollbar.pack(side='right', fill='y')
        self.texto_log.config(yscrollcommand=scrollbar.set)
        
    def criar_aba_producao(self):
        # Frame principal
        frame_principal = ttk.LabelFrame(self.frame_producao, text="Novos Pedidos")
        frame_principal.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Botão atualizar
        ttk.Button(frame_principal, text="Atualizar Lista", 
                  command=self.atualizar_lista_pedidos).pack(pady=5)
        
        # Treeview para mostrar pedidos
        self.tree_pedidos = ttk.Treeview(frame_principal, 
                                        columns=('ID', 'Produto', 'Qtd', 'Comprador'),
                                        show='headings', height=8)
        
        self.tree_pedidos.heading('ID', text='ID Pedido')
        self.tree_pedidos.heading('Produto', text='Produto')
        self.tree_pedidos.heading('Qtd', text='Quantidade')
        self.tree_pedidos.heading('Comprador', text='Comprador')
        
        self.tree_pedidos.pack(pady=10)
        
        # Frame para seleções
        frame_selecoes = ttk.Frame(frame_principal)
        frame_selecoes.pack(pady=10)
        
        # Seleção de máquina
        ttk.Label(frame_selecoes, text="Máquina:").grid(row=0, column=0, padx=5)
        self.combo_maquina = ttk.Combobox(frame_selecoes, values=self.sistema.maquinas)
        self.combo_maquina.grid(row=0, column=1, padx=5)
        
        # Seleção de operador
        ttk.Label(frame_selecoes, text="Operador:").grid(row=0, column=2, padx=5)
        self.combo_operador = ttk.Combobox(frame_selecoes, values=self.sistema.operadores)
        self.combo_operador.grid(row=0, column=3, padx=5)
        
        # Botão processar
        ttk.Button(frame_selecoes, text="Processar Pedido", 
                  command=self.processar_pedido).grid(row=0, column=4, padx=10)
        
    def gerar_pedidos(self):
        try:
            qtd = int(self.entrada_qtd.get())
            self.texto_log.delete(1.0, tk.END)
            
            for i in range(qtd):
                pedido = self.gerador.gerar_pedido()
                self.gerador.adicionar_pedido_planilha(pedido)
                
                log_msg = f"Pedido {i+1}: {pedido['Id Pedido']} - {pedido['Produto']} (Qtd: {pedido['Qtd']}) - R$ {pedido['Valor']:.2f}\n"
                self.texto_log.insert(tk.END, log_msg)
                
            messagebox.showinfo("Sucesso", f"{qtd} pedido(s) gerado(s) com sucesso!")
            
        except ValueError:
            messagebox.showerror("Erro", "Digite um número válido!")
            
    def atualizar_lista_pedidos(self):
        # Limpa lista atual
        for item in self.tree_pedidos.get_children():
            self.tree_pedidos.delete(item)
            
        # Carrega novos pedidos
        novos_pedidos = self.sistema.identificar_novos_pedidos()
        
        for _, pedido in novos_pedidos.iterrows():
            self.tree_pedidos.insert('', 'end', values=(
                pedido['Id Pedido'],
                pedido['Produto'],
                pedido['Qtd'],
                pedido['Nome Comprador']
            ))
            
    def processar_pedido(self):
        # Verifica se há pedido selecionado
        selection = self.tree_pedidos.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione um pedido!")
            return
            
        # Verifica se máquina e operador foram selecionados
        if not self.combo_maquina.get() or not self.combo_operador.get():
            messagebox.showwarning("Aviso", "Selecione máquina e operador!")
            return
            
        # Obtém dados do pedido selecionado
        item = self.tree_pedidos.item(selection[0])
        id_pedido = item['values'][0]
        
        # Busca pedido completo
        novos_pedidos = self.sistema.identificar_novos_pedidos()
        pedido = novos_pedidos[novos_pedidos['Id Pedido'] == id_pedido].iloc[0]
        
        # Cria item de produção
        item_producao = self.sistema.criar_item_producao(
            pedido, 
            self.combo_maquina.get(), 
            self.combo_operador.get()
        )
        
        # Adiciona à planilha
        self.sistema.adicionar_item_producao(item_producao)
        
        # Atualiza lista
        self.atualizar_lista_pedidos()
        
        messagebox.showinfo("Sucesso", f"Pedido {id_pedido} processado com sucesso!")
        
    def executar(self):
        self.root.mainloop()

# Para executar
if __name__ == "__main__":
    app = InterfaceGrafica()
    app.executar()
