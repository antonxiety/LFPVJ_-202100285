from dataclasses import dataclass

@dataclass
class Token:
    lexema: str
    tipo: str
    fila: int
    columna: int
    
@dataclass
class ErrorLexico:
    caracter: str
    descripcion: str
    fila: int
    columna: int
    
class AnalizadorLexico:
    
    def __init__(self):
        self.tokens = []
        self.errores = []
        self.palabras_reservadas = {"PixeLang", "config", "paint", "BOARD", "columns", "rows",
            "NAME", "PIXEL", "HORIZONTAL", "VERTICAL", "FILLOUT", "PAINT-ALL"
        }
        
        self.simbolos = {"{", "}", ":", ";", ","}
        
    def agregar_token(self, lexema, tipo, fila, columna):
        self.tokens.append(Token(lexema, tipo, fila, columna))
        
    def agregar_error(self, caracter, descripcion, fila, columna):
        self.errores.append(ErrorLexico(caracter, descripcion, fila, columna))
        
    def analizar(self, entrada):
        self.tokens = []
        self.errores = []
        
        i = 0
        fila = 1
        columna = 1
        
        while i < len(entrada):
            c = entrada[i]
            
            #ESPACIOS Y SALTOS DE LINEA
            if c == " " or c == "\t":
                columna += 1
                i += 1
                continue
            
            if c == "\n":
                fila +=1
                columna =1
                i += 1
                continue
            
            if c == "\r":
                i +=1
                continue
        
            #PALABRAS RESERVADAS 
            if c.isalpha():
                inicio_columna = columna
                buffer = ""
                
                while i < len(entrada) and (entrada[i].isalnum() or entrada[i] == "__"):
                    buffer += entrada[i]
                    i +=1
                    columna +=1
                    
                if buffer in self.palabras_reservadas:
                    self.agregar_token(buffer, "PALABRA_RESERVADA", fila, inicio_columna)
                else:
                    self.agregar_error(buffer, f"Palabra no reconocida: {buffer}", fila, inicio_columna)
                continue
            
            #NUMEROS
            if c.isdigit():
                inicio_columna = columna
                buffer = ""
                
                while i < len(entrada) and entrada[i].isdigit():
                    buffer += entrada[i]
                    i += 1
                    columna += 1
                    
                self.agregar_token(buffer, "NUMERO", fila, inicio_columna)
                continue
            
            #CADENAS DE TEXTO
            if c == '"':
                inicio_columna = columna
                buffer = '"'
                i += 1
                columna +=1
                cadena_cerrada = False
                
                while i < len(entrada):
                    if entrada[i] == "\n":
                        self.agregar_error(buffer, "Cadena de texto no cerrada", fila, inicio_columna)
                        cadena_cerrada = None   
                        break
                        
                    if entrada [i] == '"':
                        buffer += '"'
                        i += 1
                        columna += 1
                        cadena_cerrada = True   
                        break
                    
                    buffer += entrada[i]
                    i+= 1
                    columna += 1
                    
                if cadena_cerrada is True: 
                    self.agregar_token(buffer, "CADENA_TEXTO", fila, inicio_columna)
                
                elif cadena_cerrada is False:
                    self.agregar_error(buffer, "Cadena de texto no cerrada (fin de archivo)", fila, inicio_columna)
                    
                continue
            
            #COLORES HEXADECIMALES
            
            if c == "#":
                inicio_columna = columna
                buffer = "#"
                i += 1
                columna += 1
                
                while i < len(entrada) and entrada[i].isalnum():
                    buffer += entrada[i]
                    i += 1
                    columna += 1
                    
                hex_parte = buffer[1:]
                es_hex_valido =(
                    len(hex_parte) == 6 and
                    all(ch in "0123456789abcdefABCDEF" for ch in hex_parte)
                )
                
                if es_hex_valido:
                    self.agregar_token(buffer, "COLOR_HEX", fila, inicio_columna)
                else: 
                    self.agregar_error(buffer, "Color hexadecimal no valido", fila, inicio_columna)
                continue
            
            #SIMBOLOS
            if c in self.simbolos:
                self.agregar_token(c, "SIMBOLO", fila, columna)
                
                i += 1
                columna +=1
                continue
            
            #CARACTER NO RECONOCIDO
            self.agregar_error(c, "Caracter no reconocido",fila, columna)
            i +=1
            columna +=1
            
            #METODOS DE REPORTE
            def imprimir_tokens(self):
                print("\nTOKENS RECONOCIDOS")
                print("-" *65)
                print(f"{'Lexema' :<20}{'Tipo':<25}{'Fila': <5} {'Columna'}")
                print("-" * 65)
                for token in self.tokens:
                    print(f"{token.lexema:<20} {token.tipo:<25} {token.fila:<5} {token.columna}")
                    
            def imprimir_errores(self):
                print("\ERRORES LEXICOS")
                print("-" * 65)
                if not self.errores:
                    print("No se encontraron errores lexicos. Codigo limpio")
                    return
                
                print(f"{'Caracter':<20}{'Descripcion':<30}{'Fila':<5} {'Columna'}")
                print("-" * 65)
                for error in self.errores:
                    print(f"{error.caracter:<20} {error.descripcion:<30} {error.fila:<5} {error.columna}")
                    
        
        #PRUEBA
if __name__ == "__main__":
    codigo_prueba = """PixeLang{
    config{
    },
    BOARD: columns 10, rows 8;
    NAME: "artepixel";
    paint{
        PIXEL: 3 4 #FF5733;
        HORIZONTAL: 3 2 7 #33FF57;
        @malo
    }
}"""
    analizador = AnalizadorLexico()
    analizador.analizar(codigo_prueba)
    analizador.imprimir_tokens()
    analizador.imprimir_errores()