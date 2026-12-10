import tkinter as tk
from tkinter import ttk, messagebox
import socket
import threading
import time
import re


class ToledoApp:

    # ============================================================
    # CONFIGURAÇÃO
    # ============================================================

    DEFAULT_IP = "192.168.0.60"
    DEFAULT_PORT_COMMAND = "8881"
    DEFAULT_PORT_WEIGHT = "8080"

    STX = 0x02
    FRAME_SIZE = 16

    # ============================================================
    # INICIALIZAÇÃO
    # ============================================================

    def __init__(self, root):

        self.root = root
        self.root.title("TOLEDO TC420 - DIAGNÓSTICO")
        self.root.geometry("1050x760")
        self.root.minsize(900, 650)
        self.root.configure(bg="#101214")

        # --------------------------------------------------------
        # SOCKET DOS COMANDOS
        # --------------------------------------------------------

        self.sock_comando = None
        self.conectado_comando = False
        self.thread_comando = None

        # --------------------------------------------------------
        # SOCKET DO PESO
        # --------------------------------------------------------

        self.sock_peso = None
        self.conectado_peso = False
        self.thread_peso = None

        self.parar_peso = False
        self.parar_comando = False

        # Buffer da comunicação do peso
        self.buffer_peso = bytearray()

        # Último frame mostrado no log
        self.ultimo_frame_log = None

        # --------------------------------------------------------
        # INTERFACE
        # --------------------------------------------------------

        self.criar_interface()

        # Fechamento da janela
        self.root.protocol("WM_DELETE_WINDOW", self.fechar_programa)

    # ============================================================
    # INTERFACE
    # ============================================================

    def criar_interface(self):

        # ========================================================
        # TÍTULO
        # ========================================================

        frame_titulo = tk.Frame(
            self.root,
            bg="#101214"
        )
        frame_titulo.pack(
            fill="x",
            padx=20,
            pady=(18, 10)
        )

        tk.Label(
            frame_titulo,
            text="TOLEDO TC420",
            font=("Segoe UI", 22, "bold"),
            fg="#ffffff",
            bg="#101214"
        ).pack(anchor="w")

        tk.Label(
            frame_titulo,
            text="SISTEMA DE DIAGNÓSTICO E COMUNICAÇÃO",
            font=("Segoe UI", 10),
            fg="#888888",
            bg="#101214"
        ).pack(anchor="w")

        # ========================================================
        # CONFIGURAÇÃO DE REDE
        # ========================================================

        frame_config = tk.LabelFrame(
            self.root,
            text=" CONFIGURAÇÃO DE REDE ",
            font=("Segoe UI", 10, "bold"),
            fg="#dddddd",
            bg="#181b1f",
            bd=1,
            relief="solid"
        )

        frame_config.pack(
            fill="x",
            padx=20,
            pady=10
        )

        # IP
        tk.Label(
            frame_config,
            text="IP DO INDICADOR",
            font=("Segoe UI", 9, "bold"),
            fg="#aaaaaa",
            bg="#181b1f"
        ).grid(
            row=0,
            column=0,
            padx=(15, 5),
            pady=15,
            sticky="w"
        )

        self.entry_ip = tk.Entry(
            frame_config,
            font=("Consolas", 11),
            bg="#24282d",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
            width=18
        )
        self.entry_ip.insert(0, self.DEFAULT_IP)

        self.entry_ip.grid(
            row=0,
            column=1,
            padx=5,
            pady=15
        )

        # Porta comandos
        tk.Label(
            frame_config,
            text="PORTA COMANDOS",
            font=("Segoe UI", 9, "bold"),
            fg="#aaaaaa",
            bg="#181b1f"
        ).grid(
            row=0,
            column=2,
            padx=(25, 5),
            pady=15,
            sticky="w"
        )

        self.entry_port_comando = tk.Entry(
            frame_config,
            font=("Consolas", 11),
            bg="#24282d",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
            width=8
        )

        self.entry_port_comando.insert(
            0,
            self.DEFAULT_PORT_COMMAND
        )

        self.entry_port_comando.grid(
            row=0,
            column=3,
            padx=5,
            pady=15
        )

        # Porta peso
        tk.Label(
            frame_config,
            text="PORTA PESO",
            font=("Segoe UI", 9, "bold"),
            fg="#aaaaaa",
            bg="#181b1f"
        ).grid(
            row=0,
            column=4,
            padx=(25, 5),
            pady=15,
            sticky="w"
        )

        self.entry_port_peso = tk.Entry(
            frame_config,
            font=("Consolas", 11),
            bg="#24282d",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
            width=8
        )

        self.entry_port_peso.insert(
            0,
            self.DEFAULT_PORT_WEIGHT
        )

        self.entry_port_peso.grid(
            row=0,
            column=5,
            padx=5,
            pady=15
        )

        # ========================================================
        # BOTÕES DE CONEXÃO
        # ========================================================

        self.btn_comando = tk.Button(
            frame_config,
            text="CONECTAR COMANDOS",
            font=("Segoe UI", 9, "bold"),
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.alternar_comando
        )

        self.btn_comando.grid(
            row=0,
            column=6,
            padx=(25, 8),
            pady=12
        )

        self.btn_peso = tk.Button(
            frame_config,
            text="CONECTAR PESO",
            font=("Segoe UI", 9, "bold"),
            bg="#16a34a",
            fg="white",
            activebackground="#15803d",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.alternar_peso
        )

        self.btn_peso.grid(
            row=0,
            column=7,
            padx=8,
            pady=12
        )

        # ========================================================
        # STATUS DAS CONEXÕES
        # ========================================================

        frame_status = tk.Frame(
            self.root,
            bg="#101214"
        )

        frame_status.pack(
            fill="x",
            padx=20,
            pady=5
        )

        # Status comandos
        frame_status_comando = tk.Frame(
            frame_status,
            bg="#181b1f",
            bd=1,
            relief="solid"
        )

        frame_status_comando.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 5)
        )

        tk.Label(
            frame_status_comando,
            text="COMANDOS — PORTA 8881",
            font=("Segoe UI", 9, "bold"),
            fg="#888888",
            bg="#181b1f"
        ).pack(
            anchor="w",
            padx=12,
            pady=(8, 2)
        )

        self.lbl_status_comando = tk.Label(
            frame_status_comando,
            text="● DESCONECTADO",
            font=("Segoe UI", 11, "bold"),
            fg="#ef4444",
            bg="#181b1f"
        )

        self.lbl_status_comando.pack(
            anchor="w",
            padx=12,
            pady=(0, 8)
        )

        # Status peso
        frame_status_peso = tk.Frame(
            frame_status,
            bg="#181b1f",
            bd=1,
            relief="solid"
        )

        frame_status_peso.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(5, 0)
        )

        tk.Label(
            frame_status_peso,
            text="PESO — PORTA 8080",
            font=("Segoe UI", 9, "bold"),
            fg="#888888",
            bg="#181b1f"
        ).pack(
            anchor="w",
            padx=12,
            pady=(8, 2)
        )

        self.lbl_status_peso = tk.Label(
            frame_status_peso,
            text="● DESCONECTADO",
            font=("Segoe UI", 11, "bold"),
            fg="#ef4444",
            bg="#181b1f"
        )

        self.lbl_status_peso.pack(
            anchor="w",
            padx=12,
            pady=(0, 8)
        )

        # ========================================================
        # VISOR DO PESO
        # ========================================================

        frame_peso = tk.Frame(
            self.root,
            bg="#181b1f",
            bd=1,
            relief="solid"
        )

        frame_peso.pack(
            fill="x",
            padx=20,
            pady=10
        )

        tk.Label(
            frame_peso,
            text="PESO EM TEMPO REAL",
            font=("Segoe UI", 11, "bold"),
            fg="#888888",
            bg="#181b1f"
        ).pack(
            pady=(15, 0)
        )

        self.lbl_peso = tk.Label(
            frame_peso,
            text="---.- kg",
            font=("Consolas", 58, "bold"),
            fg="#00ff88",
            bg="#181b1f"
        )

        self.lbl_peso.pack(
            pady=8
        )

        self.lbl_peso_status = tk.Label(
            frame_peso,
            text="AGUARDANDO COMUNICAÇÃO",
            font=("Segoe UI", 9, "bold"),
            bg="#181b1f",
            fg="#888888",
            pady=5
        )

        self.lbl_peso_status.pack(
            pady=(0, 15)
        )

        # ========================================================
        # COMANDOS RÁPIDOS
        # ========================================================

        frame_comandos = tk.LabelFrame(
            self.root,
            text=" COMANDOS RÁPIDOS ",
            font=("Segoe UI", 10, "bold"),
            fg="#dddddd",
            bg="#181b1f",
            bd=1,
            relief="solid"
        )

        frame_comandos.pack(
            fill="x",
            padx=20,
            pady=10
        )

        botoes = [
            ("ZERO HEX", "02 5A 03"),
            ("ZERO HEX 2", "02 41 5A 03"),
            ("ZERO ASCII", "Z"),
            ("TARA", "02 54 03"),
            ("ZERO Z", "02 7A 03"),
            ("AZ", "AZ")
        ]

        for i, (texto, comando) in enumerate(botoes):

            btn = tk.Button(
                frame_comandos,
                text=texto,
                font=("Segoe UI", 9, "bold"),
                bg="#292d33",
                fg="#ffffff",
                activebackground="#3b4048",
                activeforeground="#ffffff",
                relief="flat",
                cursor="hand2",
                command=lambda c=comando: self.enviar_comando_rapido(c)
            )

            btn.grid(
                row=0,
                column=i,
                padx=6,
                pady=12,
                sticky="ew"
            )

            frame_comandos.columnconfigure(
                i,
                weight=1
            )

        # ========================================================
        # COMANDO MANUAL
        # ========================================================

        frame_manual = tk.Frame(
            self.root,
            bg="#101214"
        )

        frame_manual.pack(
            fill="x",
            padx=20,
            pady=5
        )

        tk.Label(
            frame_manual,
            text="COMANDO MANUAL",
            font=("Segoe UI", 9, "bold"),
            fg="#888888",
            bg="#101214"
        ).pack(
            side="left",
            padx=(0, 8)
        )

        self.entry_manual = tk.Entry(
            frame_manual,
            font=("Consolas", 11),
            bg="#24282d",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat"
        )

        self.entry_manual.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=7
        )

        self.entry_manual.bind(
            "<Return>",
            lambda event: self.enviar_manual()
        )

        tk.Button(
            frame_manual,
            text="ENVIAR",
            font=("Segoe UI", 9, "bold"),
            bg="#7c3aed",
            fg="white",
            activebackground="#6d28d9",
            relief="flat",
            cursor="hand2",
            command=self.enviar_manual
        ).pack(
            side="left",
            padx=(8, 0),
            ipadx=15,
            ipady=4
        )

        # ========================================================
        # LOG
        # ========================================================

        frame_log = tk.LabelFrame(
            self.root,
            text=" LOG DE COMUNICAÇÃO ",
            font=("Segoe UI", 10, "bold"),
            fg="#dddddd",
            bg="#181b1f",
            bd=1,
            relief="solid"
        )

        frame_log.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(5, 15)
        )

        self.txt_log = tk.Text(
            frame_log,
            font=("Consolas", 9),
            bg="#0b0d0f",
            fg="#cccccc",
            insertbackground="#ffffff",
            relief="flat",
            wrap="word"
        )

        self.txt_log.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        scrollbar = ttk.Scrollbar(
            frame_log,
            orient="vertical",
            command=self.txt_log.yview
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.txt_log.configure(
            yscrollcommand=scrollbar.set
        )

        self.log(
            "SISTEMA INICIADO."
        )

        self.log(
            f"IP PADRÃO: {self.DEFAULT_IP}"
        )

        self.log(
            f"PORTA COMANDOS: {self.DEFAULT_PORT_COMMAND}"
        )

        self.log(
            f"PORTA PESO: {self.DEFAULT_PORT_WEIGHT}"
        )

    # ============================================================
    # LOG
    # ============================================================

    def log(self, mensagem):

        def atualizar():

            horario = time.strftime("%H:%M:%S")

            self.txt_log.insert(
                "end",
                f"[{horario}] {mensagem}\n"
            )

            self.txt_log.see("end")

        try:
            self.root.after(0, atualizar)
        except:
            pass

    # ============================================================
    # VALIDAÇÃO
    # ============================================================

    def obter_configuracao(self):

        ip = self.entry_ip.get().strip()

        try:
            porta_comando = int(
                self.entry_port_comando.get().strip()
            )

            porta_peso = int(
                self.entry_port_peso.get().strip()
            )

        except ValueError:

            messagebox.showerror(
                "ERRO",
                "AS PORTAS DEVEM SER NÚMEROS."
            )

            return None

        if not ip:

            messagebox.showerror(
                "ERRO",
                "INFORME O IP DO INDICADOR."
            )

            return None

        return ip, porta_comando, porta_peso

    # ============================================================
    # CONEXÃO COMANDOS
    # ============================================================

    def alternar_comando(self):

        if self.conectado_comando:
            self.desconectar_comando()
        else:
            self.conectar_comando()

    def conectar_comando(self):

        config = self.obter_configuracao()

        if not config:
            return

        ip, porta, _ = config

        self.log(
            f"TENTANDO CONECTAR COMANDOS EM {ip}:{porta}"
        )

        self.btn_comando.config(
            state="disabled",
            text="CONECTANDO..."
        )

        thread = threading.Thread(
            target=self._conectar_comando_thread,
            args=(ip, porta),
            daemon=True
        )

        thread.start()

    def _conectar_comando_thread(self, ip, porta):

        try:

            sock = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            sock.settimeout(5)

            inicio = time.time()

            sock.connect(
                (ip, porta)
            )

            tempo = time.time() - inicio

            sock.settimeout(1)

            self.sock_comando = sock
            self.conectado_comando = True
            self.parar_comando = False

            self.log(
                f"COMANDOS CONECTADO: {ip}:{porta} "
                f"({tempo:.2f}s)"
            )

            self.root.after(
                0,
                self.atualizar_status_comando,
                True,
                ""
            )

            # Thread para possíveis respostas do indicador
            self.thread_comando = threading.Thread(
                target=self.receber_comando,
                daemon=True
            )

            self.thread_comando.start()

        except Exception as e:

            erro = self.formatar_erro_socket(e)

            self.log(
                f"ERRO COMANDOS: {erro}"
            )

            self.root.after(
                0,
                self.atualizar_status_comando,
                False,
                erro
            )

    # ============================================================
    # RECEBIMENTO COMANDOS
    # ============================================================

    def receber_comando(self):

        while (
            self.conectado_comando
            and not self.parar_comando
        ):

            try:

                dados = self.sock_comando.recv(4096)

                if not dados:

                    self.log(
                        "COMANDOS: EQUIPAMENTO FECHOU A CONEXÃO."
                    )

                    break

                self.log(
                    "[RX COMANDOS HEX]: "
                    + dados.hex(" ").upper()
                )

                try:

                    ascii_data = dados.decode(
                        "ascii",
                        errors="replace"
                    )

                    self.log(
                        f"[RX COMANDOS ASCII]: "
                        f"{repr(ascii_data)}"
                    )

                except:
                    pass

            except socket.timeout:
                continue

            except Exception as e:

                if self.conectado_comando:

                    self.log(
                        f"ERRO RX COMANDOS: "
                        f"{self.formatar_erro_socket(e)}"
                    )

                break

        if self.conectado_comando:

            self.root.after(
                0,
                self.desconectar_comando
            )

    # ============================================================
    # STATUS COMANDOS
    # ============================================================

    def atualizar_status_comando(
        self,
        conectado,
        erro=""
    ):

        if conectado:

            self.lbl_status_comando.config(
                text="● CONECTADO",
                fg="#22c55e"
            )

            self.btn_comando.config(
                state="normal",
                text="DESCONECTAR COMANDOS",
                bg="#dc2626"
            )

        else:

            self.lbl_status_comando.config(
                text="● DESCONECTADO",
                fg="#ef4444"
            )

            self.btn_comando.config(
                state="normal",
                text="CONECTAR COMANDOS",
                bg="#2563eb"
            )

            if erro:

                self.lbl_status_comando.config(
                    text="● ERRO",
                    fg="#ef4444"
                )

                self.log(
                    f"DETALHE COMANDOS: {erro}"
                )

    # ============================================================
    # DESCONEXÃO COMANDOS
    # ============================================================

    def desconectar_comando(self):

        self.parar_comando = True
        self.conectado_comando = False

        if self.sock_comando:

            try:
                self.sock_comando.shutdown(
                    socket.SHUT_RDWR
                )
            except:
                pass

            try:
                self.sock_comando.close()
            except:
                pass

        self.sock_comando = None

        self.log(
            "COMUNICAÇÃO DE COMANDOS DESCONECTADA."
        )

        self.atualizar_status_comando(
            False
        )

    # ============================================================
    # CONEXÃO PESO
    # ============================================================

    def alternar_peso(self):

        if self.conectado_peso:
            self.desconectar_peso()
        else:
            self.conectar_peso()

    def conectar_peso(self):

        config = self.obter_configuracao()

        if not config:
            return

        ip, _, porta = config

        self.log(
            f"TENTANDO CONECTAR PESO EM {ip}:{porta}"
        )

        self.btn_peso.config(
            state="disabled",
            text="CONECTANDO..."
        )

        self.lbl_status_peso.config(
            text="● CONECTANDO...",
            fg="#f59e0b"
        )

        self.lbl_peso_status.config(
            text=f"TENTANDO CONECTAR EM {ip}:{porta}",
            fg="#f59e0b"
        )

        thread = threading.Thread(
            target=self._conectar_peso_thread,
            args=(ip, porta),
            daemon=True
        )

        thread.start()

    def _conectar_peso_thread(self, ip, porta):

        sock = None

        try:

            sock = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            # Timeout somente para a tentativa inicial
            sock.settimeout(5)

            inicio = time.time()

            sock.connect(
                (ip, porta)
            )

            tempo = time.time() - inicio

            # Depois da conexão, deixa recv bloquear
            # para receber os frames continuamente.
            sock.settimeout(1)

            self.sock_peso = sock
            self.conectado_peso = True
            self.parar_peso = False
            self.buffer_peso.clear()

            self.log(
                f"PESO CONECTADO: {ip}:{porta} "
                f"({tempo:.2f}s)"
            )

            self.root.after(
                0,
                self.atualizar_status_peso,
                True,
                ""
            )

            self.thread_peso = threading.Thread(
                target=self.receber_peso,
                daemon=True
            )

            self.thread_peso.start()

        except Exception as e:

            erro = self.formatar_erro_socket(e)

            self.log(
                f"ERRO AO CONECTAR PESO: {erro}"
            )

            if sock:

                try:
                    sock.close()
                except:
                    pass

            self.sock_peso = None
            self.conectado_peso = False

            self.root.after(
                0,
                self.atualizar_status_peso,
                False,
                erro
            )

    # ============================================================
    # RECEBIMENTO DO PESO
    # ============================================================

    def receber_peso(self):

        self.log(
            "RECEPTOR DE PESO INICIADO."
        )

        while (
            self.conectado_peso
            and not self.parar_peso
        ):

            try:

                dados = self.sock_peso.recv(4096)

                if not dados:

                    self.log(
                        "PESO: EQUIPAMENTO FECHOU A CONEXÃO."
                    )

                    break

                # Adiciona ao buffer
                self.buffer_peso.extend(
                    dados
                )

                # Processa os frames
                self.processar_buffer_peso()

            except socket.timeout:

                # Timeout normal.
                # Continua aguardando os próximos frames.
                continue

            except Exception as e:

                if self.conectado_peso:

                    erro = self.formatar_erro_socket(e)

                    self.log(
                        f"ERRO NA LEITURA DO PESO: {erro}"
                    )

                break

        if self.conectado_peso:

            self.root.after(
                0,
                self._peso_foi_desconectado
            )

    # ============================================================
    # PROCESSAMENTO DO BUFFER
    # ============================================================

    def processar_buffer_peso(self):

        while True:

            # Procura STX
            try:

                indice_stx = self.buffer_peso.index(
                    self.STX
                )

            except ValueError:

                # Não existe STX.
                self.buffer_peso.clear()

                return

            # Descarta lixo antes do STX
            if indice_stx > 0:

                del self.buffer_peso[
                    :indice_stx
                ]

            # Ainda não temos 16 bytes
            if len(self.buffer_peso) < self.FRAME_SIZE:

                return

            # Pega exatamente os 16 bytes observados
            frame = bytes(
                self.buffer_peso[
                    :self.FRAME_SIZE
                ]
            )

            # Remove frame do buffer
            del self.buffer_peso[
                :self.FRAME_SIZE
            ]

            # Processa
            self.processar_frame_peso(
                frame
            )

    # ============================================================
    # PROCESSA FRAME
    # ============================================================

    def processar_frame_peso(
        self,
        frame
    ):

        # --------------------------------------------------------
        # LOG HEX
        # --------------------------------------------------------

        hex_frame = frame.hex(
            " "
        ).upper()

        # --------------------------------------------------------
        # ASCII
        # --------------------------------------------------------

        ascii_frame = frame.decode(
            "ascii",
            errors="replace"
        )

        # O frame observado anteriormente foi:
        #
        # 02 2A 30 20 30 30 30 30 30 37 30 30 30 30 30 30
        #
        # ASCII:
        #
        # \x02*0 000007000000

        # Evita inundar o log porque o frame chega
        # repetidamente.
        if hex_frame != self.ultimo_frame_log:

            self.ultimo_frame_log = hex_frame

            self.log(
                f"[RX PESO HEX]: {hex_frame}"
            )

            self.log(
                f"[RX PESO ASCII]: {repr(ascii_frame)}"
            )

        # --------------------------------------------------------
        # PARSER
        # --------------------------------------------------------

        peso = self.extrair_peso(
            frame
        )

        if peso is None:

            self.log(
                "PESO: FRAME RECEBIDO, "
                "MAS NÃO FOI POSSÍVEL INTERPRETAR."
            )

            self.root.after(
                0,
                self.mostrar_status_peso,
                "FRAME RECEBIDO - FORMATO NÃO RECONHECIDO",
                "#f59e0b"
            )

            return

        # --------------------------------------------------------
        # ATUALIZA VISOR
        # --------------------------------------------------------

        self.root.after(
            0,
            self.atualizar_peso,
            peso
        )

    # ============================================================
    # EXTRAI PESO
    # ============================================================

    def extrair_peso(
        self,
        frame
    ):

        if len(frame) < 16:
            return None

        if frame[0] != self.STX:
            return None

        try:

            conteudo = frame[1:].decode(
                "ascii",
                errors="ignore"
            )

        except:
            return None

        # Esperado:
        #
        # *0 000007000000

        if conteudo.startswith("*0 "):

            campo = conteudo[3:]

        else:

            # Fallback: pega os números
            campo = conteudo

        # Mantém somente números
        numeros = re.sub(
            r"[^0-9]",
            "",
            campo
        )

        if len(numeros) < 6:
            return None

        # --------------------------------------------------------
        # PROTOCOLO OBSERVADO
        # --------------------------------------------------------
        #
        # 000007000000
        #
        # Os primeiros 6 dígitos:
        #
        # 000007
        #
        # correspondem ao 7 kg observado fisicamente.
        #
        # Portanto:
        #
        # 000007 -> 7.0 kg
        #
        # A escala para pesos decimais ainda deve ser
        # validada com o indicador em outros pesos.
        # --------------------------------------------------------

        seis_digitos = numeros[:6]

        try:

            valor = int(
                seis_digitos
            )

        except ValueError:

            return None

        return float(valor)

    # ============================================================
    # ATUALIZA VISOR
    # ============================================================

    def atualizar_peso(
        self,
        peso
    ):

        self.lbl_peso.config(
            text=f"{peso:0.1f} kg"
        )

        self.lbl_peso_status.config(
            text="PESO RECEBIDO EM TEMPO REAL",
            fg="#22c55e"
        )

        self.lbl_status_peso.config(
            text="● CONECTADO / RECEBENDO",
            fg="#22c55e"
        )

    # ============================================================
    # STATUS PESO
    # ============================================================

    def atualizar_status_peso(
        self,
        conectado,
        erro=""
    ):

        if conectado:

            self.lbl_status_peso.config(
                text="● CONECTADO / AGUARDANDO PESO",
                fg="#22c55e"
            )

            self.lbl_peso_status.config(
                text="CONEXÃO ESTABELECIDA - AGUARDANDO DADOS",
                fg="#22c55e"
            )

            self.btn_peso.config(
                state="normal",
                text="DESCONECTAR PESO",
                bg="#dc2626"
            )

        else:

            self.lbl_status_peso.config(
                text="● ERRO",
                fg="#ef4444"
            )

            if erro:

                self.lbl_peso_status.config(
                    text=f"ERRO: {erro}",
                    fg="#ef4444"
                )

                self.log(
                    f"DETALHE DA PORTA 8080: {erro}"
                )

            else:

                self.lbl_peso_status.config(
                    text="DESCONECTADO",
                    fg="#888888"
                )

            self.btn_peso.config(
                state="normal",
                text="CONECTAR PESO",
                bg="#16a34a"
            )

    # ============================================================
    # STATUS QUANDO EQUIPAMENTO FECHA
    # ============================================================

    def _peso_foi_desconectado(self):

        if not self.conectado_peso:
            return

        self.conectado_peso = False

        if self.sock_peso:

            try:
                self.sock_peso.close()
            except:
                pass

        self.sock_peso = None

        self.atualizar_status_peso(
            False,
            "CONEXÃO ENCERRADA PELO INDICADOR"
        )

    def mostrar_status_peso(
        self,
        texto,
        cor
    ):

        self.lbl_peso_status.config(
            text=texto,
            fg=cor
        )

    # ============================================================
    # DESCONEXÃO PESO
    # ============================================================

    def desconectar_peso(self):

        self.parar_peso = True
        self.conectado_peso = False

        if self.sock_peso:

            try:

                self.sock_peso.shutdown(
                    socket.SHUT_RDWR
                )

            except:
                pass

            try:

                self.sock_peso.close()

            except:
                pass

        self.sock_peso = None

        self.buffer_peso.clear()

        self.log(
            "COMUNICAÇÃO DE PESO DESCONECTADA."
        )

        self.atualizar_status_peso(
            False
        )

    # ============================================================
    # ENVIA COMANDO RÁPIDO
    # ============================================================

    def enviar_comando_rapido(
        self,
        comando
    ):

        if not self.conectado_comando:

            messagebox.showwarning(
                "COMANDOS",
                "CONECTE PRIMEIRO A PORTA 8881."
            )

            return

        comando = comando.strip()

        # Se tiver somente hex válido, envia HEX
        if self.eh_hex(
            comando
        ):

            try:

                dados = bytes.fromhex(
                    comando
                )

            except Exception as e:

                self.log(
                    f"ERRO HEX: {e}"
                )

                return

            self.enviar_bytes(
                dados,
                f"[TX HEX]: {dados.hex(' ').upper()}"
            )

        else:

            dados = (
                comando + "\r"
            ).encode(
                "ascii",
                errors="replace"
            )

            self.enviar_bytes(
                dados,
                f"[TX ASCII]: {repr(comando + chr(13))}"
            )

    # ============================================================
    # COMANDO MANUAL
    # ============================================================

    def enviar_manual(
        self
    ):

        comando = self.entry_manual.get().strip()

        if not comando:
            return

        if not self.conectado_comando:

            messagebox.showwarning(
                "COMANDOS",
                "CONECTE PRIMEIRO A PORTA 8881."
            )

            return

        if self.eh_hex(
            comando
        ):

            try:

                dados = bytes.fromhex(
                    comando
                )

            except Exception as e:

                self.log(
                    f"ERRO HEX: {e}"
                )

                return

            self.enviar_bytes(
                dados,
                f"[TX HEX]: {dados.hex(' ').upper()}"
            )

        else:

            dados = (
                comando + "\r"
            ).encode(
                "ascii",
                errors="replace"
            )

            self.enviar_bytes(
                dados,
                f"[TX ASCII]: {repr(comando + chr(13))}"
            )

    # ============================================================
    # ENVIA BYTES
    # ============================================================

    def enviar_bytes(
        self,
        dados,
        mensagem_log
    ):

        try:

            self.sock_comando.sendall(
                dados
            )

            self.log(
                mensagem_log + " -> ENVIADO"
            )

        except Exception as e:

            erro = self.formatar_erro_socket(
                e
            )

            self.log(
                f"ERRO AO ENVIAR COMANDO: {erro}"
            )

            messagebox.showerror(
                "ERRO DE COMUNICAÇÃO",
                erro
            )

    # ============================================================
    # VERIFICA HEX
    # ============================================================

    def eh_hex(
        self,
        texto
    ):

        texto_limpo = re.sub(
            r"\s+",
            "",
            texto
        )

        if not texto_limpo:
            return False

        if len(texto_limpo) % 2 != 0:
            return False

        return bool(
            re.fullmatch(
                r"[0-9A-Fa-f]+",
                texto_limpo
            )
        )

    # ============================================================
    # ERRO SOCKET
    # ============================================================

    def formatar_erro_socket(
        self,
        erro
    ):

        if isinstance(
            erro,
            ConnectionRefusedError
        ):

            return (
                "CONEXÃO RECUSADA. "
                "A PORTA NÃO ESTÁ ACEITANDO CONEXÕES."
            )

        if isinstance(
            erro,
            TimeoutError
        ):

            return (
                "TIMEOUT. "
                "O INDICADOR NÃO RESPONDEU."
            )

        if isinstance(
            erro,
            socket.timeout
        ):

            return (
                "TIMEOUT. "
                "O INDICADOR NÃO RESPONDEU."
            )

        if isinstance(
            erro,
            ConnectionResetError
        ):

            return (
                "CONEXÃO RESETADA PELO INDICADOR."
            )

        if isinstance(
            erro,
            ConnectionAbortedError
        ):

            return (
                "CONEXÃO ABORTADA PELO EQUIPAMENTO OU REDE."
            )

        if isinstance(
            erro,
            OSError
        ):

            codigo = getattr(
                erro,
                "winerror",
                None
            )

            if codigo == 10061:

                return (
                    "CONEXÃO RECUSADA (Windows 10061). "
                    "VERIFIQUE SE A PORTA ESTÁ CORRETA "
                    "E SE O SERVIÇO ESTÁ ATIVO."
                )

            if codigo == 10060:

                return (
                    "TIMEOUT (Windows 10060). "
                    "VERIFIQUE IP, REDE E PORTA."
                )

            if codigo == 10051:

                return (
                    "REDE INACESSÍVEL (Windows 10051)."
                )

            if codigo == 10065:

                return (
                    "HOST INACESSÍVEL (Windows 10065)."
                )

        return str(
            erro
        )

    # ============================================================
    # FECHAR PROGRAMA
    # ============================================================

    def fechar_programa(
        self
    ):

        self.log(
            "ENCERRANDO PROGRAMA..."
        )

        self.parar_comando = True
        self.parar_peso = True

        self.conectado_comando = False
        self.conectado_peso = False

        # Comandos
        if self.sock_comando:

            try:
                self.sock_comando.shutdown(
                    socket.SHUT_RDWR
                )
            except:
                pass

            try:
                self.sock_comando.close()
            except:
                pass

        # Peso
        if self.sock_peso:

            try:
                self.sock_peso.shutdown(
                    socket.SHUT_RDWR
                )
            except:
                pass

            try:
                self.sock_peso.close()
            except:
                pass

        self.sock_comando = None
        self.sock_peso = None

        self.root.destroy()


# ================================================================
# MAIN
# ================================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = ToledoApp(
        root
    )

    root.mainloop()
