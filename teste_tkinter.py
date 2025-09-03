try:
    import tkinter as tk
    root = tk.Tk()
    root.title("Teste")
    tk.Label(root, text="Tkinter funcionando!").pack()
    root.geometry("300x100")
    root.mainloop()
    print("Tkinter OK!")
except Exception as e:
    print(f"Erro no tkinter: {e}")
