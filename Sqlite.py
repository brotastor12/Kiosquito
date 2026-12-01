import sqlite3
from datetime import datetime
con = sqlite3.connect("Kioscodb.db")
cur = con.cursor() 
class Base:  
    
    def nuevadb():
        cur.executescript("""
            BEGIN;
            CREATE TABLE "productos" ("nombre"	TEXT NOT NULL UNIQUE,
	        "precio"	INTEGER NOT NULL,
	        "categoria"	TEXT
            ); 
            CREATE TABLE "categorias" (
	        "nombre"	TEXT NOT NULL UNIQUE
            );
            CREATE TABLE "ventas" (
	        "fecha"	TEXT NOT NULL UNIQUE,
	        "monto"	INTEGER);
            CREATE TABLE "VentasHoy" (
	        "fecha"	TEXT NOT NULL UNIQUE,
	        "total"	INTEGER NOT NULL);
            COMMIT;""")

    def get_precio(prod) -> int: 
        res = cur.execute("""SELECT precio FROM productos WHERE "nombre" = ?""", (prod,))
        return res.fetchone()[0]
    
    def getTotal(fecha):
        res = cur.execute("""SELECT monto FROM ventas WHERE fecha = ?""", (fecha,))
        return res.fetchone()[0]
    
    def modificarCat(cat, viejo):
        cur.execute("""UPDATE "categorias" SET "nombre" = ? WHERE "nombre" = ?;""", (cat, viejo))
        cur.execute("""UPDATE "productos" SET "categoria" = ? WHERE "categoria" = ?;""", (cat, viejo))
        con.commit()
        return
    
    def modificarProdnom(prod, precio, cat, viejo):
        cur.execute("""UPDATE "productos"
                    SET "nombre" = ?, "precio"= ?, "categoria" = ?
                    WHERE "nombre" = ?;""", (prod, precio, cat, viejo))
        con.commit()
    
    def modificarProd(prod, cat, precio):
        cur.execute("""UPDATE "productos"
                     SET "precio"= ?, "categoria" = ?
                    WHERE "nombre" = ?;""", (precio, cat, prod))
        con.commit()

    def agregar_prod(nombre, precio, categoria):
        cur.execute('INSERT INTO productos VALUES (?, ?, ? )', (nombre, precio, categoria))
        con.commit()
    
    
    def agregar_cat(categoria):
        cur.execute("INSERT INTO categorias VALUES ('%s')" % categoria)
        con.commit()
    
    def agregar_venta(horario, monto):
        cur.execute('INSERT INTO "ventasHoy" VALUES (?, ?)', (horario, monto))
        con.commit()
    
    def mostrar_ventasHoy(fecha):
        res = cur.execute("""SELECT * FROM "VentasHoy" WHERE "fecha" LIKE  ? || '%'""", (fecha,)).fetchall()
        return res
    
    def mostrar_vtas():
        res = cur.execute("""SELECT * FROM "ventas";""")
        return res.fetchall()
    
    def eliminar_venta(horario):
        cur.execute('DELETE FROM "VentasHoy" WHERE "fecha" = "%s"' % horario)
        con.commit()
    
    def setTotal(fecha):
        res = cur.execute("""SELECT SUM(total) FROM VentasHoy WHERE "fecha" LIKE  ? || '%'""", (fecha,)).fetchall()[0]
        if res[0] == None:
            res = [0]
        cur.execute("""UPDATE "ventas"
                     SET "monto"= ?
                    WHERE "fecha" = ?;""", (res[0], fecha,))
        con.commit()
        return res[0]


    def agregar_vtas(fecha, monto):
        cur.execute('INSERT INTO "ventas" VALUES (?, ?)', (fecha, monto))
        con.commit()


    def mostrar_prods():
        res = cur.execute('SELECT * FROM productos').fetchall()
        return res
    
    def mostrar_cats():
        res = cur.execute('SELECT * FROM categorias').fetchall()
        return res
    
    def filtrar_prods(cat):
        res = cur.execute('SELECT * FROM productos WHERE categoria = "%s"' % cat).fetchall()
        return res
    
    def eliminar_prod(prod):
        cur.execute('DELETE FROM "productos" WHERE "nombre" = "%s"' % prod)
        con.commit()
    
    def eliminar_cat(cat):
        cur.execute('DELETE FROM "categorias" WHERE "nombre" = "%s"' % cat)
        con.commit()

    def repetidoprod(prod):
        res = cur.execute('SELECT "nombre" FROM "productos" WHERE "nombre" LIKE "%s"' % prod)
        return res.fetchall() != []
    
    def repetidocat(cat):
        res = cur.execute('SELECT "nombre" FROM "categorias" WHERE "nombre" LIKE "%s"' % cat)
        return res.fetchall() != []

    def vtanoEsta(fecha):
        res = cur.execute('SELECT "nombre" FROM "ventas" WHERE "fecha" = "%s"' % fecha)
        return res.fetchall() == []


