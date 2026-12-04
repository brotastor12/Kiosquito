from datetime import datetime
from Sqlite import Base


class Carro:
    def __init__(self) -> None:
        self.carro: dict[int, dict] = {}
        self.hora = datetime.now()

    def agregar_producto(self, prod_id: int, nombre: str) -> bool:
        if prod_id not in self.carro:
            precio = Base.get_precio(prod_id)
            self.carro[prod_id] = {
                "fecha": self.hora.strftime("%Y-%m-%d_%H:%M:%S"),
                "nombre": nombre,
                "cantidad": 1,
                "precio_u": precio,
                "monto": precio,
            }
            return True

        item = self.carro[prod_id]
        item["cantidad"] += 1
        item["monto"] = item["precio_u"] * item["cantidad"]
        return False

    def agregar_productos(self, prod_id: int, cant: int) -> int:
        item = self.carro[prod_id]
        item["cantidad"] = cant
        item["monto"] = item["precio_u"] * cant
        return item["monto"]

    def eliminar_producto(self, prod_id: int) -> None:
        self.carro.pop(prod_id, None)