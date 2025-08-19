import json
import sqlite3
import math
from typing import List, Tuple, Dict, Any

class LectorJSON:
    def __init__(self, ruta_json: str):
        self.__ruta_json = ruta_json
        self.__datos = None  

    def leer_y_mostrar(self) -> None:
        """Leer el JSON y muestrar todos los estudiantes."""
        try:
            with open(self.__ruta_json, "r", encoding="utf-8") as f:
                contenido = json.load(f)
            self.__datos = contenido.get("estudiantes", [])
            print("=== Estudiantes en el JSON ===")
            for e in self.__datos:
                print(e)
        except FileNotFoundError:
            raise ValueError(f"No se encontró el archivo JSON: {self.__ruta_json}")
        except json.JSONDecodeError:
            raise ValueError("El JSON tiene un formato inválido.")

    def filtrar_por_nombre(self, nombre_busqueda: str) -> Tuple[str, int]:

        if self.__datos is None:
            raise ValueError("Primero debe ejecutar leer_y_mostrar() para cargar los datos.")

        buscado = nombre_busqueda.strip().lower()
        for e in self.__datos:
            if str(e.get("nombre", "")).strip().lower() == buscado:
                bd = str(e.get("bd", "")).strip()
                consecutivo = int(e.get("consecutivo"))
                return bd, consecutivo
        raise ValueError(f"No se encontró el estudiante con nombre: {nombre_busqueda}")

class ConexionBD:
    def __init__(self, ruta_db: str):
        self.__ruta_db = ruta_db

    @staticmethod
    def calcular_pk(consecutivo: int) -> int:
        
        # Cálculo seguro paso a paso:
        # 42 * 24 = 1008; 1009 - 1008 = 1; (1) + 1 = 2
        # Para generalidad:
        resto = int(math.fmod(consecutivo, 42))
        return resto + 1

    def obtener_frase(self, pk: int) -> str:
        """
        Consulta la frase oculta en ExamenFinal_query usando el id (pk).
    
        """
        try:
            conn = sqlite3.connect(self.__ruta_db)
            cur = conn.cursor()
            cur.execute("SELECT frase FROM ExamenFinal_query WHERE id = ?", (pk,))
            fila = cur.fetchone()
            conn.close()
        except sqlite3.Error:
            raise ValueError(f"No se pudo conectar o consultar la base de datos: {self.__ruta_db}")

        if not fila or fila[0] is None:
            raise ValueError(f"No se encontró la frase para id={pk}")
        return str(fila[0])

class Mision:
    """
     frase y las 3 misiones (transformaciones de cadena).
    
    """
    def __init__(self, frase: str):
        if not isinstance(frase, str) or frase == "":
            raise ValueError("Frase inválida.")
        self.frase = frase
        self.funciones_usadas: List[str] = []

    def mision1_normalizar_espacios(self):
        # strip() para bordes, split/join para espacios múltiples
        original = self.frase
        self.frase = " ".join(self.frase.strip().split())
        if self.frase != original:
            self.funciones_usadas.extend(["strip", "split", "join"])

    def mision2_limpieza_basica(self):
        # Reemplazos básicos de dobles signos o caracteres erráticos
        original = self.frase
        tmp = (self.frase
               .replace(" ,", ",")
               .replace(" .", ".")
               .replace("  ", " "))
        if tmp != original:
            self.funciones_usadas.append("replace")
        self.frase = tmp

    def mision3_capitalizar_oracion(self):
        # Capitalización estilo oración: primera letra mayúscula, resto como está
        if self.frase:
            original = self.frase
            self.frase = self.frase[0].upper() + self.frase[1:]
            if self.frase != original:
                self.funciones_usadas.append("upper")

    def resolver(self) -> Tuple[str, List[str]]:
        try:
            self.mision1_normalizar_espacios()
            self.mision2_limpieza_basica()
            self.mision3_capitalizar_oracion()
            return self.frase, self.funciones_usadas
        except Exception:
            raise ValueError("Error al resolver las misiones de texto.")

def main():
    # 1) Leer JSON y mostrar todo
    lector = LectorJSON("archivo1.json")
    lector.leer_y_mostrar()

    # 2) solo el registro:
    #    nombre: " @NDR3@ F3RN@ND@ "
    nombre_objetivo = " @NDR3@ F3RN@ND@ "
    bd, consecutivo = lector.filtrar_por_nombre(nombre_objetivo)
    print(f"\nSeleccionado => BD: {bd}, Consecutivo: {consecutivo}")

    # 3) Calcular pk con f(n) = (n % 42) + 1
    # Verificación aritmética para 1009:
    # 1009 mod 42+1
    conexion = ConexionBD("examen2.db")
    pk = conexion.calcular_pk(consecutivo)
    print(f"PK calculado: {pk}")

    # 4) Consultar frase
    frase = conexion.obtener_frase(pk)
    print(f"Frase original (BD): {frase}")

    # 5) Resolver misiones de texto
    m = Mision(frase)
    frase_final, funciones = m.resolver()

    print("\n=== RESULTADO FINAL ===")
    print("Frase corregida:", frase_final)
    print("Funciones de string usadas:", funciones)

if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        print(" Error:", e)
