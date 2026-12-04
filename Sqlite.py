import sqlite3

con = sqlite3.connect("Kioscodb.db")
con.execute("PRAGMA foreign_keys = ON;")
cur = con.cursor()


class Base:
    @staticmethod
    def get_precio(prod_id: int) -> int:
        res = cur.execute(
            "SELECT precio FROM productos WHERE id = ?",
            (prod_id,),
        ).fetchone()
        return res[0] if res else 0

    @staticmethod
    def getTotal(fecha: str) -> int:
        res = cur.execute(
            "SELECT monto FROM ventas WHERE fecha = ?",
            (str(fecha),),
        ).fetchone()
        return res[0] if res else 0

    @staticmethod
    def modificarCat(cat_id: int, nuevo_nombre: str) -> None:
        cur.execute(
            "UPDATE categorias SET nombre = ? WHERE id = ?",
            (nuevo_nombre, cat_id),
        )
        con.commit()

    @staticmethod
    def modificarProd(
        prod_id: int, nombre: str, precio: int, categoria_id: int | None
    ) -> None:
        cur.execute(
            """UPDATE productos
               SET nombre = ?, precio = ?, categoria_id = ?
               WHERE id = ?""",
            (nombre, precio, categoria_id, prod_id),
        )
        con.commit()

    @staticmethod
    def agregar_prod(nombre: str, precio: int, categoria_id: int | None) -> int:
        cur.execute(
            "INSERT INTO productos (nombre, precio, categoria_id) VALUES (?, ?, ?)",
            (nombre, precio, categoria_id),
        )
        con.commit()
        return cur.lastrowid

    @staticmethod
    def agregar_cat(nombre: str) -> int:
        cur.execute(
            "INSERT INTO categorias (nombre) VALUES (?)",
            (nombre,),
        )
        con.commit()
        return cur.lastrowid

    @staticmethod
    def agregar_venta(horario: str, monto: int) -> None:
        cur.execute(
            "INSERT INTO VentasHoy (fecha, total) VALUES (?, ?)",
            (horario, monto),
        )
        con.commit()

    @staticmethod
    def eliminar_venta(horario: str) -> None:
        cur.execute(
            "DELETE FROM VentasHoy WHERE fecha = ?",
            (horario,),
        )
        con.commit()

    @staticmethod
    def setTotal(fecha: str) -> int:
        res = cur.execute(
            "SELECT COALESCE(SUM(total), 0) FROM VentasHoy WHERE fecha LIKE ? || '%'",
            (str(fecha),),
        ).fetchone()
        total = res[0] if res else 0
        cur.execute(
            "UPDATE ventas SET monto = ? WHERE fecha = ?",
            (total, str(fecha)),
        )
        con.commit()
        return total

    @staticmethod
    def agregar_vtas(fecha: str, monto: int) -> None:
        cur.execute(
            "INSERT INTO ventas (fecha, monto) VALUES (?, ?)",
            (str(fecha), monto),
        )
        con.commit()

    @staticmethod
    def mostrar(tabla: str, fecha: str | None = None) -> list[tuple]:
        if tabla == "productos":
            return cur.execute(
                """SELECT p.id, p.nombre, p.precio, COALESCE(c.nombre, 'Sin categoría')
                   FROM productos p
                   LEFT JOIN categorias c ON p.categoria_id = c.id"""
            ).fetchall()

        if tabla == "categorias":
            return cur.execute("SELECT id, nombre FROM categorias").fetchall()

        if tabla == "ventas":
            return cur.execute("SELECT fecha, monto FROM ventas").fetchall()

        if tabla == "VentasHoy":
            return cur.execute(
                "SELECT fecha, total FROM VentasHoy WHERE fecha LIKE ? || '%'",
                (str(fecha or ""),),
            ).fetchall()

        raise ValueError(f"Tabla no válida: {tabla}")

    @staticmethod
    def filtrar_prods(cat_id: int) -> list[tuple]:
        return cur.execute(
            """SELECT p.id, p.nombre, p.precio, COALESCE(c.nombre, 'Sin categoría')
               FROM productos p
               LEFT JOIN categorias c ON p.categoria_id = c.id
               WHERE p.categoria_id = ?""",
            (cat_id,),
        ).fetchall()

    @staticmethod
    def eliminar_prod(prod_id: int) -> None:
        cur.execute("DELETE FROM productos WHERE id = ?", (prod_id,))
        con.commit()

    @staticmethod
    def eliminar_cat(cat_id: int) -> None:
        cur.execute("DELETE FROM categorias WHERE id = ?", (cat_id,))
        con.commit()

    @staticmethod
    def repetidoprod(nombre: str, excluir_id: int | None = None) -> bool:
        if excluir_id is not None:
            res = cur.execute(
                "SELECT 1 FROM productos WHERE LOWER(nombre) = LOWER(?) AND id != ?",
                (nombre, excluir_id),
            ).fetchone()
        else:
            res = cur.execute(
                "SELECT 1 FROM productos WHERE LOWER(nombre) = LOWER(?)",
                (nombre,),
            ).fetchone()
        return res is not None

    @staticmethod
    def repetidocat(nombre: str, excluir_id: int | None = None) -> bool:
        if excluir_id is not None:
            res = cur.execute(
                "SELECT 1 FROM categorias WHERE LOWER(nombre) = LOWER(?) AND id != ?",
                (nombre, excluir_id),
            ).fetchone()
        else:
            res = cur.execute(
                "SELECT 1 FROM categorias WHERE LOWER(nombre) = LOWER(?)",
                (nombre,),
            ).fetchone()
        return res is not None

    @staticmethod
    def vtanoEsta(fecha: str) -> bool:
        res = cur.execute(
            "SELECT 1 FROM ventas WHERE fecha = ?",
            (str(fecha),),
        ).fetchone()
        return res is None