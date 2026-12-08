
import json
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from uuid import uuid4


# ==========================================
# CONFIGURAÇÕES
# ==========================================

APP_TITLE = "TaskManager"
DATA_FILE = Path(__file__).resolve().parent / "tarefas.json"

COLORS = {
    "background": "#F4F6FB",
    "surface": "#FFFFFF",
    "primary": "#4968E8",
    "primary_dark": "#3551CC",
    "sidebar": "#19233B",
    "text": "#202B43",
    "muted": "#8490A5",
    "border": "#E8ECF3",
    "success": "#16A477",
    "success_bg": "#E6F7F1",
    "warning": "#D99025",
    "warning_bg": "#FFF4DF",
    "danger": "#DF5260",
    "danger_bg": "#FDECEF",
}


# ==========================================
# APLICAÇÃO
# ==========================================

class TaskManager:

    def __init__(self, root):

        self.root = root
        self.root.title("TaskManager | Produtividade")
        self.root.geometry("1050x720")
        self.root.minsize(850, 620)
        self.root.configure(bg=COLORS["background"])

        self.tasks = []
        self.filter_var = tk.StringVar(value="Todas")
        self.search_var = tk.StringVar()

        self.load_tasks()
        self.configure_styles()
        self.create_interface()
        self.refresh_tasks()

    # ======================================
    # ESTILOS
    # ======================================

    def configure_styles(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=COLORS["surface"],
            foreground=COLORS["text"],
            rowheight=45,
            fieldbackground=COLORS["surface"],
            font=("Segoe UI", 10),
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background="#F5F7FC",
            foreground=COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=(12, 14)
        )

        style.map(
            "Treeview",
            background=[("selected", "#E9EDFF")],
            foreground=[("selected", COLORS["primary_dark"])]
        )

        style.configure(
            "TCombobox",
            padding=8,
            font=("Segoe UI", 10)
        )

    # ======================================
    # COMPONENTES VISUAIS
    # ======================================

    def create_button(
        self, parent, text, command,
        color=None, foreground="white",
        hover=None, width=None
    ):

        color = color or COLORS["primary"]
        hover = hover or COLORS["primary_dark"]

        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=foreground,
            activebackground=hover,
            activeforeground=foreground,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=16,
            pady=10,
            width=width
        )

        button.bind(
            "<Enter>",
            lambda event: button.config(bg=hover)
        )

        button.bind(
            "<Leave>",
            lambda event: button.config(bg=color)
        )

        return button

    def create_card(self, parent, title, value, color):

        card = tk.Frame(
            parent,
            bg=COLORS["surface"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=18,
            pady=15
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 12)
        )

        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 9, "bold"),
            bg=COLORS["surface"],
            fg=COLORS["muted"]
        ).pack(anchor="w")

        label = tk.Label(
            card,
            text=value,
            font=("Segoe UI", 25, "bold"),
            bg=COLORS["surface"],
            fg=color
        )

        label.pack(anchor="w", pady=(5, 0))

        return label

    # ======================================
    # INTERFACE PRINCIPAL
    # ======================================

    def create_interface(self):

        # Cabeçalho

        header = tk.Frame(
            self.root,
            bg=COLORS["sidebar"],
            height=115
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        header_content = tk.Frame(
            header,
            bg=COLORS["sidebar"]
        )

        header_content.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=20
        )

        tk.Label(
            header_content,
            text="TaskManager",
            font=("Segoe UI", 25, "bold"),
            bg=COLORS["sidebar"],
            fg="white"
        ).pack(anchor="w")

        tk.Label(
            header_content,
            text="Seu espaço para organizar tarefas e acompanhar resultados.",
            font=("Segoe UI", 10),
            bg=COLORS["sidebar"],
            fg="#B9C4DA"
        ).pack(anchor="w", pady=(3, 0))

        # Conteúdo

        content = tk.Frame(
            self.root,
            bg=COLORS["background"]
        )

        content.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=25
        )

        # Título da seção

        tk.Label(
            content,
            text="Visão geral",
            font=("Segoe UI", 19, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"]
        ).pack(anchor="w")

        tk.Label(
            content,
            text="Gerencie suas atividades de maneira simples e eficiente.",
            font=("Segoe UI", 10),
            bg=COLORS["background"],
            fg=COLORS["muted"]
        ).pack(anchor="w", pady=(3, 18))

        # Estatísticas

        stats = tk.Frame(
            content,
            bg=COLORS["background"]
        )

        stats.pack(fill="x", pady=(0, 22))

        self.total_label = self.create_card(
            stats, "TOTAL DE TAREFAS", "0", COLORS["primary"]
        )

        self.pending_label = self.create_card(
            stats, "PENDENTES", "0", COLORS["warning"]
        )

        self.completed_label = self.create_card(
            stats, "CONCLUÍDAS", "0", COLORS["success"]
        )

        # Área de ações

        actions = tk.Frame(
            content,
            bg=COLORS["background"]
        )

        actions.pack(fill="x", pady=(0, 15))

        self.create_button(
            actions,
            "+ Nova tarefa",
            self.add_task
        ).pack(side="left")

        self.create_button(
            actions,
            "Editar",
            self.edit_task,
            color="#E8EDFF",
            foreground=COLORS["primary"],
            hover="#D9E1FF"
        ).pack(side="left", padx=8)

        self.create_button(
            actions,
            "Excluir",
            self.delete_task,
            color=COLORS["danger_bg"],
            foreground=COLORS["danger"],
            hover="#FAD9DF"
        ).pack(side="left")

        # Pesquisa e filtros

        filters = tk.Frame(
            content,
            bg=COLORS["background"]
        )

        filters.pack(fill="x", pady=(0, 15))

        search_frame = tk.Frame(
            filters,
            bg=COLORS["surface"],
            highlightbackground=COLORS["border"],
            highlightthickness=1
        )

        search_frame.pack(
            side="left",
            fill="x",
            expand=True
        )

        tk.Label(
            search_frame,
            text="⌕",
            font=("Segoe UI", 18),
            bg=COLORS["surface"],
            fg=COLORS["muted"]
        ).pack(side="left", padx=(12, 5))

        self.search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=("Segoe UI", 10),
            relief="flat",
            bg=COLORS["surface"],
            fg=COLORS["text"]
        )

        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=11,
            padx=5
        )

        self.search_entry.insert(0, "Buscar tarefa...")

        self.search_entry.bind(
            "<FocusIn>",
            self.clear_search_placeholder
        )

        self.search_var.trace_add(
            "write",
            lambda *_: self.refresh_tasks()
        )

        self.filter_combo = ttk.Combobox(
            filters,
            textvariable=self.filter_var,
            values=["Todas", "Pendente", "Concluída"],
            state="readonly",
            width=15
        )

        self.filter_combo.pack(
            side="left",
            padx=(12, 0),
            ipady=5
        )

        self.filter_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_tasks()
        )

        # Tabela

        table_card = tk.Frame(
            content,
            bg=COLORS["surface"],
            highlightbackground=COLORS["border"],
            highlightthickness=1
        )

        table_card.pack(
            fill="both",
            expand=True
        )

        tk.Label(
            table_card,
            text="Lista de tarefas",
            font=("Segoe UI", 12, "bold"),
            bg=COLORS["surface"],
            fg=COLORS["text"]
        ).pack(anchor="w", padx=18, pady=15)

        table_container = tk.Frame(
            table_card,
            bg=COLORS["surface"]
        )

        table_container.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 12)
        )

        columns = ("title", "priority", "status")

        self.tree = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        self.tree.heading("title", text="TAREFA")
        self.tree.heading("priority", text="PRIORIDADE")
        self.tree.heading("status", text="STATUS")

        self.tree.column("title", width=500, anchor="w")
        self.tree.column("priority", width=160, anchor="center")
        self.tree.column("status", width=160, anchor="center")

        scrollbar = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.tag_configure(
            "completed",
            foreground=COLORS["success"]
        )

        self.tree.tag_configure(
            "pending",
            foreground=COLORS["text"]
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(side="right", fill="y")

        self.tree.bind(
            "<Double-1>",
            lambda event: self.edit_task()
        )

        # Rodapé

        tk.Label(
            content,
            text="TaskManager  •  Desenvolvido com Python e Tkinter",
            font=("Segoe UI", 9),
            bg=COLORS["background"],
            fg=COLORS["muted"]
        ).pack(pady=(12, 0))

    def clear_search_placeholder(self, event):

        if self.search_entry.get() == "Buscar tarefa...":
            self.search_entry.delete(0, "end")

    # ======================================
    # CARREGAR DADOS
    # ======================================

    def load_tasks(self):

        if not DATA_FILE.exists():
            self.tasks = []
            return

        try:

            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, list):
                raise ValueError("Formato de arquivo inválido.")

            for task in data:

                if not isinstance(task, dict):
                    raise ValueError("Registro de tarefa inválido.")

                if not all(
                    key in task
                    for key in ("id", "title", "priority", "status")
                ):
                    raise ValueError("Campos obrigatórios ausentes.")

                if task["status"] not in ("Pendente", "Concluída"):
                    raise ValueError("Status inválido.")

                if task["priority"] not in ("Baixa", "Média", "Alta"):
                    raise ValueError("Prioridade inválida.")

                if not isinstance(task["title"], str):
                    raise ValueError("Título inválido.")

            self.tasks = data

        except (json.JSONDecodeError, OSError, ValueError) as error:

            messagebox.showerror(
                "Erro ao carregar",
                f"Não foi possível carregar as tarefas:\n{error}"
            )

            self.tasks = []

    # ======================================
    # SALVAR DADOS
    # ======================================

    def save_tasks(self):

        try:

            with open(DATA_FILE, "w", encoding="utf-8") as file:

                json.dump(
                    self.tasks,
                    file,
                    ensure_ascii=False,
                    indent=4
                )

            return True

        except OSError as error:

            messagebox.showerror(
                "Erro ao salvar",
                f"Não foi possível salvar:\n{error}"
            )

            return False

    # ======================================
    # ATUALIZAR TABELA
    # ======================================

    def refresh_tasks(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        search = self.search_var.get().strip().lower()
        selected_filter = self.filter_var.get()

        if search == "buscar tarefa...":
            search = ""

        for task in self.tasks:

            if search not in task["title"].lower():
                continue

            if (
                selected_filter != "Todas"
                and task["status"] != selected_filter
            ):
                continue

            tag = (
                "completed"
                if task["status"] == "Concluída"
                else "pending"
            )

            self.tree.insert(
                "",
                "end",
                iid=task["id"],
                values=(
                    task["title"],
                    task["priority"],
                    task["status"]
                ),
                tags=(tag,)
            )

        self.update_statistics()

    # ======================================
    # ESTATÍSTICAS
    # ======================================

    def update_statistics(self):

        total = len(self.tasks)

        completed = sum(
            1 for task in self.tasks
            if task["status"] == "Concluída"
        )

        pending = total - completed

        self.total_label.config(text=str(total))
        self.pending_label.config(text=str(pending))
        self.completed_label.config(text=str(completed))

    # ======================================
    # FORMULÁRIO DE TAREFAS
    # ======================================

    def task_form(self, title, task=None):

        window = tk.Toplevel(self.root)

        window.title(title)
        window.geometry("480x440")
        window.minsize(480, 440)
        window.maxsize(480, 440)
        window.configure(bg=COLORS["background"])
        window.transient(self.root)
        window.grab_set()

        # Centralizar a janela em relação ao programa

        self.root.update_idletasks()

        x = self.root.winfo_rootx() + (
            self.root.winfo_width() - 480
        ) // 2

        y = self.root.winfo_rooty() + (
            self.root.winfo_height() - 440
        ) // 2

        window.geometry(f"480x440+{x}+{y}")

        # Cabeçalho do formulário

        header = tk.Frame(
            window,
            bg=COLORS["sidebar"],
            height=90
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text=title,
            font=("Segoe UI", 19, "bold"),
            bg=COLORS["sidebar"],
            fg="white"
        ).pack(anchor="w", padx=25, pady=(17, 0))

        tk.Label(
            header,
            text="Preencha os dados da sua atividade.",
            font=("Segoe UI", 9),
            bg=COLORS["sidebar"],
            fg="#B9C4DA"
        ).pack(anchor="w", padx=27, pady=(3, 0))

        # Área dos campos

        form = tk.Frame(
            window,
            bg=COLORS["background"]
        )

        form.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=18
        )

        # Nome

        tk.Label(
            form,
            text="Nome da tarefa",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"]
        ).pack(anchor="w")

        title_var = tk.StringVar(
            value=task["title"] if task else ""
        )

        title_entry = tk.Entry(
            form,
            textvariable=title_var,
            font=("Segoe UI", 11),
            bg=COLORS["surface"],
            fg=COLORS["text"],
            relief="solid",
            bd=1
        )

        title_entry.pack(
            fill="x",
            pady=(7, 17),
            ipady=9
        )

        # Prioridade

        tk.Label(
            form,
            text="Prioridade",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"]
        ).pack(anchor="w")

        priority_var = tk.StringVar(
            value=task["priority"] if task else "Média"
        )

        priority_combo = ttk.Combobox(
            form,
            textvariable=priority_var,
            values=["Baixa", "Média", "Alta"],
            state="readonly"
        )

        priority_combo.pack(
            fill="x",
            pady=(7, 17),
            ipady=5
        )

        # Status

        tk.Label(
            form,
            text="Status",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"]
        ).pack(anchor="w")

        status_var = tk.StringVar(
            value=task["status"] if task else "Pendente"
        )

        status_combo = ttk.Combobox(
            form,
            textvariable=status_var,
            values=["Pendente", "Concluída"],
            state="readonly"
        )

        status_combo.pack(
            fill="x",
            pady=(7, 0),
            ipady=5
        )

        # ==================================
        # RODAPÉ FIXO DOS BOTÕES
        # ==================================

        footer = tk.Frame(
            window,
            bg=COLORS["surface"],
            height=80,
            highlightbackground=COLORS["border"],
            highlightthickness=1
        )

        footer.pack(
            side="bottom",
            fill="x"
        )

        footer.pack_propagate(False)

        footer_content = tk.Frame(
            footer,
            bg=COLORS["surface"]
        )

        footer_content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        def save():

            task_title = title_var.get().strip()

            if not task_title:

                messagebox.showwarning(
                    "Campo obrigatório",
                    "Digite o nome da tarefa.",
                    parent=window
                )

                title_entry.focus_set()
                return

            if task:

                task["title"] = task_title
                task["priority"] = priority_var.get()
                task["status"] = status_var.get()

            else:

                self.tasks.append({
                    "id": str(uuid4()),
                    "title": task_title,
                    "priority": priority_var.get(),
                    "status": status_var.get()
                })

            if self.save_tasks():

                self.refresh_tasks()
                window.destroy()

        self.create_button(
            footer_content,
            "Salvar tarefa",
            save,
            color=COLORS["primary"],
            hover=COLORS["primary_dark"]
        ).pack(side="right")

        self.create_button(
            footer_content,
            "Cancelar",
            window.destroy,
            color="#EEF1F6",
            foreground=COLORS["text"],
            hover="#DFE4ED"
        ).pack(side="right", padx=(0, 10))

        title_entry.focus_set()

        window.bind(
            "<Escape>",
            lambda event: window.destroy()
        )

        window.bind(
            "<Return>",
            lambda event: save()
        )

    # ======================================
    # ADICIONAR
    # ======================================

    def add_task(self):
        self.task_form("Nova tarefa")

    # ======================================
    # SELECIONAR
    # ======================================

    def get_selected_task(self):

        selection = self.tree.selection()

        if not selection:

            messagebox.showwarning(
                "Atenção",
                "Selecione uma tarefa primeiro."
            )

            return None

        task_id = selection[0]

        return next(
            (
                task for task in self.tasks
                if task["id"] == task_id
            ),
            None
        )

    # ======================================
    # EDITAR
    # ======================================

    def edit_task(self):

        task = self.get_selected_task()

        if task:
            self.task_form("Editar tarefa", task)

    # ======================================
    # EXCLUIR
    # ======================================

    def delete_task(self):

        task = self.get_selected_task()

        if not task:
            return

        confirm = messagebox.askyesno(
            "Confirmar exclusão",
            f"Deseja realmente excluir:\n\n{task['title']}?"
        )

        if not confirm:
            return

        self.tasks.remove(task)

        if self.save_tasks():
            self.refresh_tasks()


# ==========================================
# INICIALIZAÇÃO
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    app = TaskManager(root)

    root.mainloop()
