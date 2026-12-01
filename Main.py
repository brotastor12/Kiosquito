from PyQt5 import QtWidgets
from PyQt5.QtWidgets import QMainWindow, QApplication, QTableWidgetItem, QSpinBox, QTableWidget, QComboBox, QPushButton, QLineEdit, QLCDNumber
from PyQt5.QtCore import Qt
from PyQt5.uic import loadUi
import sys
from Sqlite import Base
from Classes import Carro
import datetime

class Kiosco(QMainWindow):
    def __init__(self) :
        self.hoy = datetime.datetime.now().date()
        self.carrito : Carro
        super(Kiosco, self).__init__()
        loadUi('Kiosco.ui', self)

        if Base.vtanoEsta(self.hoy):
            Base.agregar_vtas(self.hoy,0)
        else:
            total = Base.getTotal(self.hoy)
            self.TotalDia.display(total)
            
        tabProds : QTableWidget = self.TablaProds
        tabCats : QTableWidget = self.TablaCats
        btn_pago : QtWidgets.QPushButton = self.Cobrar
        btn_canc : QtWidgets.QPushButton = self.Cancelar
        tabModCat :QTableWidget = self.mod_cat
        tabModProd : QTableWidget = self.mod_prod
        add_prod : QPushButton = self.Agregar_prod
        add_cat : QPushButton = self.Agregar_cat
        elim :QPushButton = self.Eliminar
        elim2 : QPushButton = self.EliminarCat
        modprod : QPushButton = self.modificar
        modcat : QPushButton = self.modcat
        elimVenta : QPushButton = self.ElimTick
        actTick : QPushButton = self.ActTick

        actTick.clicked.connect(self.actualizardia)

        elimVenta.clicked.connect(self.eliminarvtah)

        elim.clicked.connect(self.eliminarProd)
        elim2.clicked.connect(self.eliminarCat)

        modprod.clicked.connect(self.modificarProd)
        modcat.clicked.connect(self.modificarCat)
        
        add_prod.clicked.connect(self.agregar_prod)
        add_cat.clicked.connect(self.agregar_cat)
        
        tabModCat.doubleClicked.connect(self.modc)
        tabModProd.doubleClicked.connect(self.modp)
        
        btn_pago.clicked.connect(self.cobrar_carro)
        btn_canc.clicked.connect(self.cancelar_carro)
        
        self.Tabs.tabBarClicked.connect(self.mostrar_todo)
        tabCats.itemDoubleClicked.connect(self.filtrarXcat)
        tabProds.itemDoubleClicked.connect(self.agregar_carro)
        self.inicializarCats()
        self.mostrar_todo(0)

    def modp(self, item : QTableWidgetItem):
        nombre : QLineEdit = self.nombre
        precio : QSpinBox = self.precio
        nom = self.mod_prod.item(item.row(), 0).data(0)
        pre = self.mod_prod.item(item.row(), 1)
        nombre.setText(nom)
        precio.setValue(int(pre.data(0)[1:]))
        return
    


    def actualizardia(self):
        tabla : QTableWidget = self.Tabvtas
        row = tabla.currentRow()
        fecha = tabla.item(row, 0)
        if fecha == None:
            return
        Base.setTotal(fecha.data(0))
        self.mostrarvtas()
        return


    def modc(self, item : QTableWidgetItem):
        nombre : QLineEdit = self.new_cat
        nom = item.data(0)
        nombre.setText(nom)
        return

    def inicializarCats(self):
        cat : QComboBox = self.Cat
        cat2 : QComboBox = self.cats
        completador = cat.completer()
        cat.setCompleter(completador)
        datos = Base.mostrar_cats()
        i = len(datos)
        tablerow = 0
        for row in datos:
            cat2.insertItem(0,row[0])
            cat.insertItem(0,row[0])
            tablerow += 1
        return
        
    def mostrar_prodsmod(self):
        datos = Base.mostrar_prods()
        i = len(datos)
        tabla : QTableWidget = self.mod_prod
        tabla.setRowCount(i)
        tablerow = 0
        for row in datos:
            tabla.setItem(tablerow,0,QTableWidgetItem(row[0]))
            tabla.setItem(tablerow,1,QTableWidgetItem("$%s" % row[1]))
            tabla.setItem(tablerow,2,QTableWidgetItem("%s" % row[2]))
            tablerow += 1
        tabla.sortByColumn(0,0)
        return
        
    def eliminarvtah(self):
        tabla :QTableWidget = self.TabTick
        tick :QTableWidgetItem = tabla.item(tabla.currentRow(), 0)
        if tick == None:
            return
        Base.eliminar_venta(tick.data(0))
        self.mostrar_ventasHoy()
        n = Base.setTotal(self.hoy)
        self.mostrarvtas()
        self.TotalDia.display(n)
        return

    # TAB AGREGAR
    # agregar categorias
    def agregar_cat(self):
        nombre : QLineEdit = self.Cat_nom
        texto = nombre.text()
        if Base.repetidocat(texto):
            nombre.setText("REPETIDO")
            return
        if texto == "" or texto == "COMPLETAR" or texto == "REPETIDO" or texto == "AGREGADO":
            nombre.setText("COMPLETAR")
            return
        
        Base.agregar_cat(texto)
        self.Cat.insertItem(0, texto)
        self.cats.insertItem(0, texto)
        nombre.setText("AGREGADO")
        return
        

    # agregar productos
    def agregar_prod(self):
        prod : QLineEdit = self.Prod
        cat : QComboBox = self.Cat
        precio : QSpinBox = self.Precio
        texto = prod.text()
        if Base.repetidoprod(texto):
            prod.setText("REPETIDO")
            return
        if texto == "" or texto == "COMPLETAR" or texto == "REPETIDO" or texto == "AGREGADO":
            prod.setText("COMPLETAR")
            return
        Base.agregar_prod(texto, precio.value(),  cat.currentText())
        prod.setText("AGREGADO")
        return

    # TAB MODIFICAR

    # Modificar categorias
    def modificarCat(self):
        viejo = self.mod_cat.currentItem()
        new_cat : QLineEdit = self.new_cat
        texto = new_cat.text()
        if texto == "" or texto == "COMPLETAR" or texto == "REPETIDO":
                new_cat.setText("COMPLETAR")
                return
        if(Base.repetidocat(texto)):
            new_cat.setText("REPETIDO")
            return
        Base.modificarCat(texto, viejo.data(0))
        self.inicializarCats()
        self.mostrar_catsmods()
        self.mostrar_prodsmod()
        return
    
    def eliminarCat(self):
        tabla :QTableWidget = self.mod_cat
        cat :QTableWidgetItem = tabla.currentItem()
        if cat == None:
            return
        Base.eliminar_cat(cat.data(0))
        cat2 : QComboBox = self.Cat
        cats : QComboBox = self.cats
        cat2.clear()
        cats.clear()
        self.inicializarCats()
        self.mostrar_catsmods()

        return
    def eliminarProd(self):
        tabla :QTableWidget = self.mod_prod
        prod :QTableWidgetItem = tabla.item(tabla.currentRow(), 0)
        if prod == None:
            return
        Base.eliminar_prod(prod.data(0))
        self.mostrar_prodsmod()

        return
    
    # Modificar Productos
    def modificarProd(self):
        tabModProd : QTableWidget = self.mod_prod
        fila = tabModProd.currentRow()
        prod = self.nombre.text()
        if(prod == "" or prod == "COMPLETAR"):
            self.nombre.setText("COMPLETAR")
            return
        viejo = tabModProd.item(fila, 0).data(0)
        cat = self.cats.currentText()
        precio = self.precio.value()
        if (prod != viejo):
            Base.modificarProdnom(prod, precio, cat, viejo)
            self.mostrar_prodsmod()
            return
        Base.modificarProd(prod, cat, precio)
        self.mostrar_prodsmod()
        
    # VENTAS TAB

    # CARRITO

    #agregar varios a carrito por SPIN BOX
    def agregar_cant(self, val):
        tabla : QTableWidget = self.TablaCarro
        fila = tabla.currentRow()
        prod = tabla.item(fila, 0)
        if val == 0:
            self.carrito.eliminar_producto(prod.data(0))
            tabla.removeRow(fila)
            self.actualizarTotal()
            return
        precio = self.carrito.agregar_productos(prod.data(0), val)
        tabla.setItem(fila,2,QtWidgets.QTableWidgetItem("$%s" % precio))
        self.actualizarTotal()
        return

    # Agregar a carrito por doble click
    def agregar_carro(self, item):
        tabla : QTableWidget = self.TablaCarro
        tabProds : QTableWidget = self.TablaProds
        prod_row = item.row()
        nombre = tabProds.item(prod_row, 0).clone()
        precio = tabProds.item(prod_row, 1).data(0)
        i = tabla.rowCount()
        if i == 0:
            self.carrito = Carro()
        primera = self.carrito.agregar_producto(nombre.data(0))
        if primera:
            tabla.insertRow(i) # nueva fila
            #contador
            cantidad = QSpinBox(tabla)
            # agrego el producto
            tabla.setItem(i,0,nombre)
            # inserto el spinbox (contador de cantidad)
            tabla.setCellWidget(i,1, cantidad)
            # el spinbox avanza 1
            cantidad.stepUp() 
            
            #Cambio el precioTotal
            tabla.setItem(i,2,QTableWidgetItem("%s" % precio))
            
            #Conectar el nuevo spinbox a agregar_cant
            cantidad.valueChanged.connect(self.agregar_cant)
        else:
            elem = tabla.findItems(nombre.data(0), Qt.MatchFlags())[0]
            fila = elem.row()
            contador : QSpinBox = tabla.cellWidget(fila, 1)
            contador.valueChanged.disconnect()
            contador.stepUp()
            n = contador.value()
            precio = self.carrito.agregar_productos(nombre.data(0),n)
            tabla.setItem(fila,2,QTableWidgetItem("$%s" % precio))
            contador.valueChanged.connect(self.agregar_cant)
        self.actualizarTotal()
        return
    def actualizarTotal(self):
        contador : QLCDNumber = self.total
        actual = contador.intValue()
        num = 0
        tabla : QTableWidget = self.TablaCarro
        n = 0
        while n < tabla.rowCount():
            i = int(tabla.item(n, 2).data(0)[1:])
            num += i
            n += 1
        contador.display(num)
    # cancelar venta
    def cancelar_carro(self):
        self.carrito = None
        carro : QTableWidget = self.TablaCarro
        carro.setRowCount(0)
        self.total.display(0)

    # Cobrar carro
    def cobrar_carro(self):
        if(self.TablaCarro.rowCount() == 0):
            return
        totaldia : QLCDNumber = self.TotalDia
        total : QLCDNumber = self.total
        hora : datetime.datetime = self.carrito.hora
        horario : str = "{}_{}:".format(hora.date(), hora.time())[:-8]
        Base.agregar_venta(horario, total.intValue())
        total.display(0)
        self.carrito = None
        
        carro : QTableWidget = self.TablaCarro
        carro.setRowCount(0)

        n = Base.setTotal(self.hoy)
        print(n)
        totaldia.display(n)

        return
    
    def mostrarvtas(self):
        datos = Base.mostrar_vtas()
        i = len(datos)
        tabla : QTableWidget = self.Tabvtas
        tabla.setRowCount(i)
        tablerow = 0
        for row in datos:
            tabla.setItem(tablerow,0,QTableWidgetItem(row[0]))
            tabla.setItem(tablerow,1,QTableWidgetItem("$%s" % row[1]))
            tablerow += 1
        tabla.sortItems(0,1)
        return
        
    def mostrar_ventasHoy(self):
        datos = Base.mostrar_ventasHoy(self.hoy)
        i = len(datos)
        tabla : QTableWidget = self.TabTick
        tabla.setRowCount(i)
        tablerow = 0
        for row in datos:
            tabla.setItem(tablerow,0,QTableWidgetItem(row[0]))
            tabla.setItem(tablerow,1,QTableWidgetItem("$%s" % row[1]))
            tablerow += 1
        tabla.sortItems(0,1)
        return

    # TABLAS PRODUCTOS Y CATEGORIAS
    
    # Filtrar 
    def filtrarXcat(self, item : QTableWidgetItem):
        if item.data == "todos":
            self.mostrar_prods()
        datos = Base.filtrar_prods(item.data(0))
        i = len(datos)
        tabla : QTableWidget = self.TablaProds
        tabla.setRowCount(i)
        tablerow = 0
        for row in datos:
            tabla.setItem(tablerow,0,QTableWidgetItem(row[0]))
            tabla.setItem(tablerow,1,QTableWidgetItem("$%i" % row[1]))
            tablerow += 1
        tabla.sortByColumn(0,0)
        return

    def mostrar_todo(self, index : int):
        if index == 0:
            self.mostrar_prods()
            self.mostrar_cats()
        if index == 1:
            self.mostrar_prodsmod()
            self.mostrar_catsmods()
        if index == 3:
            self.mostrar_ventasHoy()
            self.mostrarvtas()
        return
    
    def mostrar_catsmods(self):
        datos = Base.mostrar_cats()
        i = len(datos)
        tabla : QTableWidget = self.mod_cat
        tabla.setRowCount(i)
        tablerow = 0
        for row in datos:
            tabla.setItem(tablerow,0,QTableWidgetItem(row[0]))
            tablerow += 1
        tabla.sortByColumn(0,0)
        return
        

    def mostrar_cats(self):
        datos = Base.mostrar_cats()
        i = len(datos)
        tabla : QTableWidget = self.TablaCats
        tabla.setRowCount(i)
        tablerow = 0
        for row in datos:
            tabla.setItem(tablerow,0,QTableWidgetItem(row[0]))
            tablerow += 1
        tabla.sortItems(0,0)
        return

    def mostrar_prods(self):
        datos = Base.mostrar_prods()
        i = len(datos)
        tabla : QTableWidget = self.TablaProds
        tabla.setRowCount(i)
        tablerow = 0
        for row in datos:
            tabla.setItem(tablerow,0,QTableWidgetItem(row[0]))
            tabla.setItem(tablerow,1,QTableWidgetItem("$%s" % row[1]))
            tablerow += 1
        tabla.sortByColumn(0,0)
        return


if __name__ == "__main__":
    app = QApplication(sys.argv)
    mi_app = Kiosco()
    mi_app.show()

    sys.exit(app.exec())


