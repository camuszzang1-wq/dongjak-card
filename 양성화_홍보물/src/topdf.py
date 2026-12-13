"""PPTX → PDF (LibreOffice UNO).
한글과 숫자·문장부호 사이에 자동으로 끼는 간격(ParaIsCharacterDistance)을 끄고 내보낸다.
사용: python3 src/topdf.py in.pptx out.pdf
"""
import subprocess, sys, time, os
import uno
from com.sun.star.beans import PropertyValue

def prop(n, v):
    p = PropertyValue(); p.Name = n; p.Value = v; return p

def fix(shape):
    if shape.supportsService("com.sun.star.drawing.GroupShape"):
        for i in range(shape.getCount()):
            fix(shape.getByIndex(i))
        return
    if shape.ShapeType == "com.sun.star.drawing.TableShape":
        m = shape.Model
        for r in range(m.Rows.Count):
            for c in range(m.Columns.Count):
                fixtext(m.getCellByPosition(c, r))
        for r in range(m.Rows.Count):  # 간격 해제 후 행 높이 다시 맞춤
            row = m.Rows.getByIndex(r)
            try:
                row.IsAutoHeight = True
            except Exception:
                pass
        return
    if not hasattr(shape, "getText"):
        return
    fixtext(shape)

def fixtext(shape):
    try:
        cur = shape.createTextCursor(); cur.gotoStart(False); cur.gotoEnd(True)
        cur.ParaIsCharacterDistance = False
    except Exception:
        pass
    try:
        en = shape.getText().createEnumeration()
    except Exception:
        return
    while en.hasMoreElements():
        p = en.nextElement()
        try:
            p.ParaIsCharacterDistance = False
        except Exception:
            pass

def main(src, dst):
    port = 2002
    proc = subprocess.Popen(["soffice", "--headless", "--invisible", "--norestore",
                             f"--accept=socket,host=localhost,port={port};urp;"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        local = uno.getComponentContext()
        resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
        for _ in range(60):
            try:
                ctx = resolver.resolve(f"uno:socket,host=localhost,port={port};urp;StarOffice.ComponentContext"); break
            except Exception:
                time.sleep(0.5)
        else:
            raise RuntimeError("LibreOffice 연결 실패")
        desk = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        doc = desk.loadComponentFromURL(uno.systemPathToFileUrl(os.path.abspath(src)), "_blank", 0, (prop("Hidden", True),))
        pages = doc.getDrawPages()
        for i in range(pages.getCount()):
            pg = pages.getByIndex(i)
            for j in range(pg.getCount()):
                fix(pg.getByIndex(j))
        doc.storeToURL(uno.systemPathToFileUrl(os.path.abspath(dst)),
                       (prop("FilterName", "impress_pdf_Export"),))
        doc.close(True)
    finally:
        try:
            desk.terminate()
        except Exception:
            pass
        proc.wait(timeout=20) if proc.poll() is None else None

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
