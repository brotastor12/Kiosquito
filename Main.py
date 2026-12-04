import datetime
import sys
import jsonMan
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QLCDNumber,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
)
from PyQt6.uic import loadUi

from Classes import Carro
from Sqlite import Base


class Kiosco(QMainWindow):
    def __init__(self):
        super().__init__()
        self.hoy: str = datetime.date.today().isoformat()
        self.carrito: Carro | None = None
        loadUi("Kiosco.ui", self)

        if Base.vtanoEsta(self.hoy):
            Base.agregar_vtas(self.hoy, 0)
        else:
            total = Base.getTotal(self.hoy)
            self.TotalDia.display(total)

        tabProds: QTableWidget = self.TablaProds
        tabCats: QTableWidget = self.TablaCats
        btn_pago: QPushButton = self.Cobrar
        btn_canc: QPushButton = self.Cancelar
        tabModCat: QTableWidget = self.mod_cat
        tabModProd: QTableWidget = self.mod_prod
        add_prod: QPushButton = self.Agregar_prod
        add_cat: QPushButton = self.Agregar_cat
        elim: QPushButton = self.Eliminar
        elim2: QPushButton = self.EliminarCat
        modprod: QPushButton = self.modificar
        modcat: QPushButton = self.modcat
        elimVenta: QPushButton = self.ElimTick
        actTick: QPushButton = self.ActTick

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
        paym : QComboBox = self.meth
        self.settings = jsonMan.load_json("settings.json")
        paym.addItems(self.settings["payment_method"])



    def modp(self, index):
        fila = index.row()
        nom = self.mod_prod.item(fila, 0).text()
        pre = self.mod_prod.item(fila, 1).text()
        cat_item = self.mod_prod.item(fila, 2)

        self.nombre.setText(nom)
        self.precio.setValue(int(pre[1:]))
        if cat_item is not None:
            idx = self.cats.findText(cat_item.text())
            if idx >= 0:
                self.cats.setCurrentIndex(idx)

    def modc(self, index):
        self.new_cat.setText(self.mod_cat.item(index.row(), 0).text())

    def actualizardia(self):
        tabla: QTableWidget = self.Tabvtas
        row = tabla.currentRow()
        if row < 0:
            return
        fecha = tabla.item(row, 0)
        if fecha is None:
            return
        Base.setTotal(fecha.text())
        self.mostrar("ventas", self.Tabvtas, Qt.SortOrder.DescendingOrder)

    def inicializarCats(self):
        cat: QComboBox = self.Cat
        cat2: QComboBox = self.cats
        cat.clear()
        cat2.clear()
        datos = Base.mostrar("categorias")
        for cat_id, nombre in sorted(datos, key=lambda x: x[1].lower()):
            cat.addItem(nombre, cat_id)
            cat2.addItem(nombre, cat_id)

    def eliminarvtah(self):
        tabla: QTableWidget = self.TabTick
        row = tabla.currentRow()
        if row < 0:
            return
        tick = tabla.item(row, 0)
        if tick is None:
            return
        Base.eliminar_venta(tick.text())
        self.mostrar("VentasHoy", self.TabTick, Qt.SortOrder.DescendingOrder)
        n = Base.setTotal(self.hoy)
        self.mostrar("ventas", self.Tabvtas, Qt.SortOrder.DescendingOrder)
        self.TotalDia.display(n)

    # TAB AGREGAR
    def agregar_cat(self):
        nombre: QLineEdit = self.Cat_nom
        texto = nombre.text().strip()
        if texto in ("", "COMPLETAR", "REPETIDO", "AGREGADO"):
            nombre.setText("COMPLETAR")
            return
        if Base.repetidocat(texto):
            nombre.setText("REPETIDO")
            return

        Base.agregar_cat(texto)
        self.inicializarCats()
        nombre.setText("AGREGADO")

    def agregar_prod(self):
        prod: QLineEdit = self.Prod
        cat: QComboBox = self.Cat
        precio: QSpinBox = self.Precio
        texto = prod.text().strip()
        if texto in ("", "COMPLETAR", "REPETIDO", "AGREGADO"):
            prod.setText("COMPLETAR")
            return
        if Base.repetidoprod(texto):
            prod.setText("REPETIDO")
            return

        cat_id = cat.currentData()
        Base.agregar_prod(texto, precio.value(), cat_id)
        prod.setText("AGREGADO")

    # TAB MODIFICAR
    def modificarCat(self):
        viejo = self.mod_cat.currentItem()
        if viejo is None:
            return
        cat_id = viejo.data(Qt.ItemDataRole.UserRole)
        new_cat: QLineEdit = self.new_cat
        texto = new_cat.text().strip()
        if texto in ("", "COMPLETAR", "REPETIDO"):
            new_cat.setText("COMPLETAR")
            return
        if Base.repetidocat(texto, excluir_id=cat_id):
            new_cat.setText("REPETIDO")
            return

        Base.modificarCat(cat_id, texto)
        self.inicializarCats()
        self.mostrar("categorias", self.mod_cat)
        self.mostrar("productos", self.mod_prod)

    def eliminarCat(self):
        cat = self.mod_cat.currentItem()
        if cat is None:
            return
        cat_id = cat.data(Qt.ItemDataRole.UserRole)
        Base.eliminar_cat(cat_id)
        self.inicializarCats()
        self.mostrar("categorias", self.mod_cat)
        self.mostrar("productos", self.mod_prod)

    def eliminarProd(self):
        row = self.mod_prod.currentRow()
        if row < 0:
            return
        prod = self.mod_prod.item(row, 0)
        if prod is None:
            return
        prod_id = prod.data(Qt.ItemDataRole.UserRole)
        Base.eliminar_prod(prod_id)
        self.mostrar("productos", self.mod_prod)

    def modificarProd(self):
        tabModProd: QTableWidget = self.mod_prod
        fila = tabModProd.currentRow()
        if fila < 0:
            return
        prod = self.nombre.text().strip()
        if prod in ("", "COMPLETAR", "REPETIDO"):
            self.nombre.setText("COMPLETAR")
            return

        prod_id = tabModProd.item(fila, 0).data(Qt.ItemDataRole.UserRole)
        if Base.repetidoprod(prod, excluir_id=prod_id):
            self.nombre.setText("REPETIDO")
            return

        cat_id = self.cats.currentData()
        precio = self.precio.value()
        Base.modificarProd(prod_id, prod, precio, cat_id)
        self.mostrar("productos", self.mod_prod)

    # VENTAS TAB / CARRITO
    def _buscar_fila_carro(self, prod_id: int) -> int | None:
        tabla: QTableWidget = self.TablaCarro
        for fila in range(tabla.rowCount()):
            item = tabla.item(fila, 0)
            if item is not None and item.data(Qt.ItemDataRole.UserRole) == prod_id:
                return fila
        return None

    def agregar_cant(self, val: int, spinbox: QSpinBox):
        tabla: QTableWidget = self.TablaCarro
        fila = next(
            (r for r in range(tabla.rowCount()) if tabla.cellWidget(r, 1) is spinbox),
            None,
        )
        if fila is None:
            return

        prod_id = tabla.item(fila, 0).data(Qt.ItemDataRole.UserRole)
        if val == 0:
            self.carrito.eliminar_producto(prod_id)
            tabla.removeRow(fila)
            self.actualizarTotal()
            return

        precio = self.carrito.agregar_productos(prod_id, val)
        tabla.setItem(fila, 2, QTableWidgetItem(f"${precio}"))
        self.actualizarTotal()

    def agregar_carro(self, item: QTableWidgetItem):
        tabla: QTableWidget = self.TablaCarro
        tabProds: QTableWidget = self.TablaProds
        prod_row = item.row()

        nombre_item = tabProds.item(prod_row, 0).clone()
        prod_id = nombre_item.data(Qt.ItemDataRole.UserRole)
        nombre = nombre_item.text()
        precio = tabProds.item(prod_row, 1).text()

        i = tabla.rowCount()
        if i == 0:
            self.carrito = Carro()

        primera = self.carrito.agregar_producto(prod_id, nombre)
        if primera:
            tabla.insertRow(i)
            cantidad = QSpinBox(tabla)
            cantidad.setMinimum(0)
            cantidad.setMaximum(999)
            cantidad.setValue(1)

            tabla.setItem(i, 0, nombre_item)
            tabla.setCellWidget(i, 1, cantidad)
            tabla.setItem(i, 2, QTableWidgetItem(precio))

            cantidad.valueChanged.connect(
                lambda val, sb=cantidad: self.agregar_cant(val, sb)
            )
        else:
            fila = self._buscar_fila_carro(prod_id)
            if fila is not None:
                contador: QSpinBox = tabla.cellWidget(fila, 1)
                contador.blockSignals(True)
                contador.stepUp()
                n = contador.value()
                contador.blockSignals(False)

                subtotal = self.carrito.agregar_productos(prod_id, n)
                tabla.setItem(fila, 2, QTableWidgetItem(f"${subtotal}"))

        self.actualizarTotal()

    def actualizarTotal(self):
        contador: QLCDNumber = self.total
        tabla: QTableWidget = self.TablaCarro
        num = sum(int(tabla.item(n, 2).text()[1:]) for n in range(tabla.rowCount()))
        contador.display(num)

    def cancelar_carro(self):
        self.carrito = None
        self.TablaCarro.setRowCount(0)
        self.total.display(0)

    def cobrar_carro(self):
        if self.TablaCarro.rowCount() == 0 or self.carrito is None:
            return
        horario = self.carrito.hora.strftime("%Y-%m-%d_%H:%M:%S")
        Base.agregar_venta(horario, self.total.intValue())

        self.total.display(0)
        self.carrito = None
        self.TablaCarro.setRowCount(0)

        n = Base.setTotal(self.hoy)
        self.TotalDia.display(n)

    # TABLAS PRODUCTOS, CATEGORIAS Y VENTAS
    def filtrarXcat(self, item: QTableWidgetItem):
        cat_id = item.data(Qt.ItemDataRole.UserRole)
        if cat_id is None:
            self.mostrar("productos", self.TablaProds)
            return
        datos = Base.filtrar_prods(cat_id)
        self.mostrar("productos", self.TablaProds, datos=datos)

    def mostrar_todo(self, index: int):
        if index == 0:
            self.mostrar("productos", self.TablaProds)
            self.mostrar("categorias", self.TablaCats)
        elif index == 1:
            self.mostrar("productos", self.mod_prod)
            self.mostrar("categorias", self.mod_cat)
        elif index == 3:
            self.mostrar("VentasHoy", self.TabTick, Qt.SortOrder.DescendingOrder)
            self.mostrar("ventas", self.Tabvtas, Qt.SortOrder.DescendingOrder)

    def mostrar(
        self,
        tabla: str,
        tqt: QTableWidget,
        order: Qt.SortOrder = Qt.SortOrder.AscendingOrder,
        datos: list[tuple] | None = None,
    ):
        if datos is None:
            fecha = self.hoy if tabla == "VentasHoy" else None
            datos = Base.mostrar(tabla, fecha)

        tiene_id = tabla in ("productos", "categorias")
        tiene_precio = tabla in ("productos", "ventas", "VentasHoy")
        num_cols = tqt.columnCount()

        tqt.setSortingEnabled(False)
        tqt.setRowCount(len(datos))

        for row_idx, row in enumerate(datos):
            row_id = row[0] if tiene_id else None
            valores = row[1:] if tiene_id else row

            for col_idx, valor in enumerate(valores[:num_cols]):
                texto = f"${valor}" if (tiene_precio and col_idx == 1) else str(valor)
                item = QTableWidgetItem(texto)
                if col_idx == 0 and row_id is not None:
                    item.setData(Qt.ItemDataRole.UserRole, row_id)
                tqt.setItem(row_idx, col_idx, item)

        tqt.sortByColumn(0, order)

        if tqt is self.TablaCats:
            tqt.insertRow(0)
            todos_item = QTableWidgetItem("Todos")
            todos_item.setData(Qt.ItemDataRole.UserRole, None)
            tqt.setItem(0, 0, todos_item)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    mi_app = Kiosco()
    mi_app.show()
    sys.exit(app.exec())