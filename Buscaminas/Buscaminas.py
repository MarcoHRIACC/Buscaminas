import tkinter as tk
import random
from collections import deque

import ctypes
import sys

if sys.platform == "win32":
    ctypes.windll.user32.ShowWindow(ctypes.windll.kernel32.GetConsoleWindow(), 0)

class BuscaminasModerno:
    # Paleta de colores estilo Dark Slate
    BG_VENTANA = "#0f172a"
    BG_PANEL = "#1e293b"
    BG_CELDA = "#334155"
    BG_CELDA_HOVER = "#475569"
    BG_REVELADA = "#1e293b"
    BG_BANDERA = "#3b3054"
    BG_MINA_EXPLOSION = "#ef4444"
    BG_MINA_REVELADA = "#7f1d1d"
    BG_VICTORIA = "#065f46"
    ACENTO = "#38bdf8"
    TEXTO_CLARO = "#f8fafc"
    TEXTO_SUAVE = "#94a3b8"

    COLORES_NUMEROS = {
        1: "#38bdf8",  # Azul cielo
        2: "#4ade80",  # Verde esmeralda
        3: "#fb7185",  # Rojo coral
        4: "#c084fc",  # Violeta
        5: "#fb923c",  # Naranja
        6: "#2dd4bf",  # Turquesa
        7: "#facc15",  # Amarillo
        8: "#cbd5e1",  # Gris claro
    }

    NIVELES = {
        "Clásico (10x10)": (10, 10, 10),
        "Medio (12x12)": (12, 12, 22),
        "Difícil (14x14)": (14, 14, 35),
    }

    def __init__(self, ventana_principal, filas=10, columnas=10, minas=10):
        self.ventana = ventana_principal
        self.ventana.title("Buscaminas")
        self.ventana.configure(bg=self.BG_VENTANA)
        self.ventana.resizable(False, False)

        self.filas = filas
        self.columnas = columnas
        self.minas = minas
        self.nivel_actual = "Clásico (10x10)"

        self.timer_id = None
        self.tiempo = 0

        self._construir_estructura_principal()
        self.reiniciar_juego()

    def _construir_estructura_principal(self):
        # Contenedor general con márgenes limpios
        self.contenedor = tk.Frame(self.ventana, bg=self.BG_VENTANA, padx=18, pady=14)
        self.contenedor.pack(fill="both", expand=True)

        # Cabecera: Título + Selector de dificultad
        header_top = tk.Frame(self.contenedor, bg=self.BG_VENTANA)
        header_top.pack(fill="x", pady=(0, 10))

        tk.Label(
            header_top,
            text="💣 BUSCAMINAS",
            font=("Segoe UI", 14, "bold"),
            bg=self.BG_VENTANA,
            fg=self.TEXTO_CLARO,
        ).pack(side="left")

        frame_niveles = tk.Frame(header_top, bg=self.BG_VENTANA)
        frame_niveles.pack(side="right")

        self.botones_nivel = {}
        for nombre in self.NIVELES:
            etiqueta_corta = nombre.split()[0]
            btn = tk.Label(
                frame_niveles,
                text=etiqueta_corta,
                font=("Segoe UI", 9, "bold"),
                padx=8,
                pady=4,
                cursor="hand2",
            )
            btn.pack(side="left", padx=2)
            btn.bind("<Button-1>", lambda e, n=nombre: self.cambiar_nivel(n))
            self.botones_nivel[nombre] = btn

        # Panel de estadísticas (Minas | Reiniciar | Tiempo)
        self.hud = tk.Frame(self.contenedor, bg=self.BG_PANEL, padx=14, pady=10)
        self.hud.pack(fill="x", pady=(0, 10))

        self.lbl_minas = tk.Label(
            self.hud,
            text="🚩 10",
            font=("Segoe UI", 12, "bold"),
            bg=self.BG_PANEL,
            fg="#fb7185",
            width=7,
            anchor="w",
        )
        self.lbl_minas.pack(side="left")

        self.btn_reiniciar = tk.Label(
            self.hud,
            text="🔄 Nuevo juego",
            font=("Segoe UI", 10, "bold"),
            bg=self.ACENTO,
            fg="#0f172a",
            padx=12,
            pady=4,
            cursor="hand2",
        )
        self.btn_reiniciar.pack(side="left", expand=True)
        self.btn_reiniciar.bind("<Button-1>", lambda e: self.reiniciar_juego())
        self.btn_reiniciar.bind("<Enter>", lambda e: self.btn_reiniciar.config(bg="#7dd3fc"))
        self.btn_reiniciar.bind("<Leave>", lambda e: self.btn_reiniciar.config(bg=self.ACENTO))

        self.lbl_tiempo = tk.Label(
            self.hud,
            text="⏱️ 000s",
            font=("Segoe UI", 12, "bold"),
            bg=self.BG_PANEL,
            fg=self.ACENTO,
            width=7,
            anchor="e",
        )
        self.lbl_tiempo.pack(side="right")

        # Barra de estado para mensajes de juego
        self.lbl_estado = tk.Label(
            self.contenedor,
            text="Clic izquierdo: revelar  •  Clic derecho: bandera",
            font=("Segoe UI", 9),
            bg=self.BG_VENTANA,
            fg=self.TEXTO_SUAVE,
            pady=4,
        )
        self.lbl_estado.pack(fill="x", pady=(0, 6))

        # Contenedor del tablero
        self.frame_tablero = tk.Frame(self.contenedor, bg=self.BG_VENTANA)
        self.frame_tablero.pack()

        # Separador sutil y pie de página
        separador = tk.Frame(self.contenedor, bg=self.BG_PANEL, height=1)
        separador.pack(fill="x", pady=(14, 8))

        footer = tk.Frame(self.contenedor, bg=self.BG_VENTANA)
        footer.pack(fill="x")

        tk.Label(
            footer,
            text="⚡ Desarrollado con vibe coding por MarcoHR ⚡",
            font=("Segoe UI", 9, "italic"),
            bg=self.BG_VENTANA,
            fg=self.TEXTO_SUAVE,
        ).pack( anchor="center")

        self._actualizar_botones_nivel()

    def _actualizar_botones_nivel(self):
        for nombre, btn in self.botones_nivel.items():
            if nombre == self.nivel_actual:
                btn.config(bg=self.ACENTO, fg="#0f172a")
            else:
                btn.config(bg=self.BG_PANEL, fg=self.TEXTO_SUAVE)

    def cambiar_nivel(self, nombre_nivel):
        self.nivel_actual = nombre_nivel
        self.filas, self.columnas, self.minas = self.NIVELES[nombre_nivel]
        self._actualizar_botones_nivel()
        self.reiniciar_juego()

    def reiniciar_juego(self):
        if self.timer_id is not None:
            self.ventana.after_cancel(self.timer_id)
            self.timer_id = None

        self.tiempo = 0
        self.primer_turno = True
        self.juego_terminado = False
        self.casillas_reveladas = set()
        self.banderas = set()
        self.minas_pos = set()
        self.tablero_oculto = [[0 for _ in range(self.columnas)] for _ in range(self.filas)]

        self.lbl_tiempo.config(text="⏱️ 000s")
        self._actualizar_contador_minas()
        self.lbl_estado.config(
            text="Clic izquierdo: revelar  •  Clic derecho: bandera",
            fg=self.TEXTO_SUAVE,
        )

        # Limpiar y reconstruir celdas del tablero
        for widget in self.frame_tablero.winfo_children():
            widget.destroy()

        self.celdas = [[None for _ in range(self.columnas)] for _ in range(self.filas)]
        tamano_celda = 36 if self.filas <= 12 else 32

        for f in range(self.filas):
            for c in range(self.columnas):
                marco = tk.Frame(
                    self.frame_tablero,
                    width=tamano_celda,
                    height=tamano_celda,
                    bg=self.BG_CELDA,
                )
                marco.grid(row=f, column=c, padx=2, pady=2)
                marco.pack_propagate(False)

                celda = tk.Label(
                    marco,
                    text="",
                    font=("Segoe UI", 11, "bold"),
                    bg=self.BG_CELDA,
                    fg=self.TEXTO_CLARO,
                    cursor="hand2",
                )
                celda.pack(expand=True, fill="both")

                # Eventos de ratón (incluye Button-2 y Button-3 para soporte en Windows, Linux y macOS)
                celda.bind("<Button-1>", lambda e, fila=f, col=c: self.revelar(fila, col))
                celda.bind("<Button-3>", lambda e, fila=f, col=c: self.alternar_bandera(fila, col))
                celda.bind("<Button-2>", lambda e, fila=f, col=c: self.alternar_bandera(fila, col))
                celda.bind("<Enter>", lambda e, fila=f, col=c: self._hover_entrar(fila, col))
                celda.bind("<Leave>", lambda e, fila=f, col=c: self._hover_salir(fila, col))

                self.celdas[f][c] = celda

    def _hover_entrar(self, f, c):
        if not self.juego_terminado and (f, c) not in self.casillas_reveladas and (f, c) not in self.banderas:
            self.celdas[f][c].config(bg=self.BG_CELDA_HOVER)

    def _hover_salir(self, f, c):
        if not self.juego_terminado and (f, c) not in self.casillas_reveladas and (f, c) not in self.banderas:
            self.celdas[f][c].config(bg=self.BG_CELDA)

    def _generar_campo_seguro(self, fila_segura, col_segura):
        # Evita colocar minas en la primera casilla pulsada
        while len(self.minas_pos) < self.minas:
            f = random.randint(0, self.filas - 1)
            c = random.randint(0, self.columnas - 1)
            if (f, c) != (fila_segura, col_segura) and (f, c) not in self.minas_pos:
                self.minas_pos.add((f, c))
                self.tablero_oculto[f][c] = -1

        for f in range(self.filas):
            for c in range(self.columnas):
                if self.tablero_oculto[f][c] == -1:
                    continue
                self.tablero_oculto[f][c] = self._contar_minas_adyacentes(f, c)

    def _contar_minas_adyacentes(self, fila, col):
        contador = 0
        for df in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nf, nc = fila + df, col + dc
                if 0 <= nf < self.filas and 0 <= nc < self.columnas:
                    if (nf, nc) in self.minas_pos:
                        contador += 1
        return contador

    def _iniciar_cronometro(self):
        if self.juego_terminado:
            return
        self.lbl_tiempo.config(text=f"⏱️ {self.tiempo:03d}s")
        self.tiempo += 1
        self.timer_id = self.ventana.after(1000, self._iniciar_cronometro)

    def _actualizar_contador_minas(self):
        restantes = self.minas - len(self.banderas)
        self.lbl_minas.config(text=f"🚩 {restantes}")

    def alternar_bandera(self, f, c):
        if self.juego_terminado or (f, c) in self.casillas_reveladas:
            return

        if (f, c) in self.banderas:
            self.banderas.remove((f, c))
            self.celdas[f][c].config(text="", bg=self.BG_CELDA)
        else:
            self.banderas.add((f, c))
            self.celdas[f][c].config(text="🚩", bg=self.BG_BANDERA)

        self._actualizar_contador_minas()

    def revelar(self, f, c):
        if self.juego_terminado or (f, c) in self.casillas_reveladas or (f, c) in self.banderas:
            return

        if self.primer_turno:
            self.primer_turno = False
            self._generar_campo_seguro(f, c)
            self._iniciar_cronometro()

        if (f, c) in self.minas_pos:
            self._perder(f, c)
            return

        # Expansión en anchura para revelar áreas vacías sin límite de recursión
        cola = deque([(f, c)])
        while cola:
            actual_f, actual_c = cola.popleft()
            if (actual_f, actual_c) in self.casillas_reveladas or (actual_f, actual_c) in self.banderas:
                continue

            self.casillas_reveladas.add((actual_f, actual_c))
            valor = self.tablero_oculto[actual_f][actual_c]
            celda = self.celdas[actual_f][actual_c]
            celda.config(bg=self.BG_REVELADA, cursor="arrow")

            if valor > 0:
                celda.config(text=str(valor), fg=self.COLORES_NUMEROS[valor])
            else:
                for df in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        nf, nc = actual_f + df, actual_c + dc
                        if 0 <= nf < self.filas and 0 <= nc < self.columnas:
                            if (nf, nc) not in self.casillas_reveladas:
                                cola.append((nf, nc))

        self._comprobar_victoria()

    def _perder(self, mina_f, mina_c):
        self.juego_terminado = True
        if self.timer_id is not None:
            self.ventana.after_cancel(self.timer_id)
            self.timer_id = None

        for f, c in self.minas_pos:
            if (f, c) == (mina_f, mina_c):
                self.celdas[f][c].config(text="💥", bg=self.BG_MINA_EXPLOSION)
            elif (f, c) not in self.banderas:
                self.celdas[f][c].config(text="💣", bg=self.BG_MINA_REVELADA)

        for f, c in self.banderas:
            if (f, c) not in self.minas_pos:
                self.celdas[f][c].config(text="❌", bg="#78350f")

        self.lbl_estado.config(
            text="💥 ¡Boom! Pisaste una mina. Pulsa 'Nuevo juego' para reintentar.",
            fg="#fb7185",
        )

    def _comprobar_victoria(self):
        objetivo = (self.filas * self.columnas) - self.minas
        if len(self.casillas_reveladas) == objetivo:
            self.juego_terminado = True
            if self.timer_id is not None:
                self.ventana.after_cancel(self.timer_id)
                self.timer_id = None

            for f, c in self.minas_pos:
                self.celdas[f][c].config(text="🚩", bg=self.BG_VICTORIA)

            self.banderas = set(self.minas_pos)
            self._actualizar_contador_minas()

            tiempo_final = max(0, self.tiempo - 1)
            self.lbl_estado.config(
                text=f"🏆 ¡Victoria! Campo despejado en {tiempo_final}s.",
                fg="#4ade80",
            )


if __name__ == "__main__":
    ventana_principal = tk.Tk()
    juego = BuscaminasModerno(ventana_principal, filas=10, columnas=10, minas=10)
    ventana_principal.mainloop()