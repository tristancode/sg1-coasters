"""Bambu Studio project writer, copied from tristancode/3d-print-settings models/tin-rack-425/can_rack.py.
Reads bambu_project_settings.config (P1S, 0.4 mm nozzle, Textured PEI, Generic PLA) from this folder."""
import math, os

def _project_settings():
    """Bambu Studio printer/filament/process settings saved from a real project (P1S, 0.4 mm
    nozzle). Without them Bambu Studio says 'invalid config, load geometry data only' and drops
    the plate layout. Looked for next to this script and one folder up."""
    import json
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (here, os.path.dirname(here)):
        p = os.path.join(d, 'bambu_project_settings.config')
        if os.path.exists(p):
            txt = open(p, encoding='utf-8').read()
            return txt, json.loads(txt).get('version', '01.10.00.00')
    return None, '01.10.00.00'

def write_bambu_project(fn, plates, bed=256.0, title='Model'):
    """One Bambu Studio project with several plates, laid out the way Bambu Studio saves them:
    meshes in 3D/Objects/*.model, components + build items in 3D/3dmodel.model, and plate
    membership in Metadata/model_settings.config. Plates sit on Bambu's plate grid
    (columns = ceil-ish sqrt(n), stride = bed * 1.2, rows going -Y)."""
    import zipfile, uuid
    from xml.sax.saxutils import escape
    n = len(plates); r = math.sqrt(n); cols = int(round(r)) + (1 if r > round(r) else 0)
    stride = bed * 1.2
    NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
          'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
          'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
    U = lambda: str(uuid.uuid4())
    files, res, items, cfg_obj, cfg_plates, assemble, rels = {}, [], [], [], [], [], []
    oid = 0; ident = 100
    for pi, (pname, objs) in enumerate(plates):
        ox, oy = (pi % cols) * stride, -(pi // cols) * stride
        inst = []
        for name, V, F, (tx, ty) in objs:
            V = V - V.min(0)
            mid, oid = oid + 1, oid + 2                 # mesh object id, main object id
            path = f'3D/Objects/object_{mid}.model'
            body = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>',
                    ' <metadata name="BambuStudio:3mfVersion">1</metadata>', ' <resources>',
                    f'  <object id="{mid}" p:UUID="{U()}" type="model">', '   <mesh>', '    <vertices>']
            body += [f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in V]
            body += ['    </vertices>', '    <triangles>']
            body += [f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in F]
            body += ['    </triangles>', '   </mesh>', '  </object>', ' </resources>', ' <build/>', '</model>']
            files[path] = '\n'.join(body)
            rels.append(f' <Relationship Target="/{path}" Id="rel-{mid}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>')
            res.append(f'  <object id="{oid}" p:UUID="{U()}" type="model">\n   <components>\n'
                       f'    <component p:path="/{path}" objectid="{mid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
                       f'   </components>\n  </object>')
            tr = f'1 0 0 0 1 0 0 0 1 {ox + tx:.4f} {oy + ty:.4f} 0'
            items.append(f'  <item objectid="{oid}" p:UUID="{U()}" transform="{tr}" printable="1"/>')
            cfg_obj.append(f'  <object id="{oid}">\n    <metadata key="name" value="{escape(name)}"/>\n'
                           f'    <metadata key="extruder" value="1"/>\n'
                           f'    <part id="{mid}" subtype="normal_part">\n      <metadata key="name" value="{escape(name)}"/>\n'
                           f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                           f'      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n'
                           f'    </part>\n  </object>')
            inst.append(f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n'
                        f'      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{ident}"/>\n    </model_instance>')
            assemble.append(f'   <assemble_item object_id="{oid}" instance_id="0" transform="{tr}" offset="0 0 0" />')
            ident += 1
        cfg_plates.append(f'  <plate>\n    <metadata key="plater_id" value="{pi + 1}"/>\n'
                          f'    <metadata key="plater_name" value="{escape(pname)}"/>\n'
                          f'    <metadata key="locked" value="false"/>\n' + '\n'.join(inst) + '\n  </plate>')
    main = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>',
            f' <metadata name="Application">BambuStudio-{_project_settings()[1]}</metadata>',
            ' <metadata name="BambuStudio:3mfVersion">1</metadata>',
            f' <metadata name="Title">{escape(title)}</metadata>',
            ' <resources>'] + res + [' </resources>', f' <build p:UUID="{U()}">'] + items + [' </build>', '</model>']
    cfg = ['<?xml version="1.0" encoding="UTF-8"?>', '<config>'] + cfg_obj + cfg_plates + \
          ['  <assemble>'] + assemble + ['  </assemble>', '</config>']
    with zipfile.ZipFile(fn, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>')
        z.writestr('3D/3dmodel.model', '\n'.join(main))
        z.writestr('3D/_rels/3dmodel.model.rels', '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n' + '\n'.join(rels) + '\n</Relationships>')
        for p_, body in files.items(): z.writestr(p_, body)
        z.writestr('Metadata/model_settings.config', '\n'.join(cfg))
        ps = _project_settings()[0]
        if ps: z.writestr('Metadata/project_settings.config', ps)
    print(f'{os.path.basename(fn)}: Bambu Studio project, {n} plates, {oid // 2} objects')

