from Sqlite import Base
from PyQt5 import QtCore, QtWidgets
from datetime import datetime
class Carro:
    def __init__(self) -> None:
        self.productos : list = []
        self.carro = []
        self.hora = datetime.now()
    
    def agregar_producto(self, prod):
        if prod not in self.productos:
            precio = Base.get_precio(prod)
            self.productos.append(prod)
            self.carro.append(("%s_%s " % (self.hora.date(), self.hora.hour), prod, 1, precio, precio))
            return True
        else:
            i = 0
            for (fecha, producto, cantidad, precioU, monto) in self.carro:
                if producto == prod:
                    cantidad += 1
                    monto += precioU
                    return False

    def agregar_productos(self, prod, cant):
        for (fecha, producto, cantidad, precioU, monto) in self.carro:
            if producto == prod:
                cantidad += 1
                monto = precioU * cant
                return monto




    def eliminar_producto(self, prod):
        if prod in self.productos:
            for venta in self.carro:
                if venta[1] == prod:
                    self.productos.remove(venta[1])
                    self.carro.remove(venta)
                    break






