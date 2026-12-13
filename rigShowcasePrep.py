import maya.cmds as cmds
import maya.mel as mel

def getVisibilityGrp(curve):
    GRPvis = True
    control=curve 
    while GRPvis:
        parent = cmds.listRelatives(control, p=True)
        if parent:
            parent=parent[0]
            if "GRP" in parent:
                vis = cmds.getAttr(f"{parent}.visibility")
                if not vis: 
                    GRPvis = False
            control = parent
        if not parent:
            break

    return GRPvis
                

def prep(namespace : str | None ):
    if namespace:
        allCurves = cmds.ls(f"{namespace}*CTRL", type='transform')
    else: 
        allCurves = cmds.ls("*CTRL", type='transform')
    print(allCurves)

    colours = ["red", "blue", "yellow", "white", "pink", "green"]
    colourIndex = [(1,0,0), (0,0,1), (1,1,0), (1,1,1), (0.7,0,0.6), (0,1,0)]
    index = (13, 6, 17, 16, 9 ,14)
    cols = {}

    for c, i, ix in zip(colours, colourIndex, index):
        Mat = cmds.shadingNode("standardSurface", n = c, asShader= True)
        cmds.setAttr(f"{Mat}.baseColor", *i, type="double3")
        cols[c] = [Mat, ix, []]

    print(cols)

    for c in allCurves: 
        shape = None
        print(c)
        if c:
            shape = cmds.listRelatives(c, shapes=True, fullPath=True, type="nurbsCurve")
            visibility = cmds.getAttr(f"{c}.visibility")
            grpVis = getVisibilityGrp(c)

            if shape and visibility and grpVis:
                colour = cmds.getAttr(f"{shape[0]}.overrideColor")

                for shape in shape:
                    key = next((k for k, v in cols.items() if v[1] == colour), None)
                    if key:
                        cols[key][-1].append(shape)
    count = 0
    sweep = []
    for obj, v in cols.items():
        try:
            count += 1
            shapes = v[-1]
            colour = v[0]
            sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name= f"{obj}SG")
            cmds.connectAttr(f"{colour}.outColor", f"{sg}.surfaceShader", force=True)

            premeshes = cmds.ls(type='mesh', long=True)

            cmds.select(shapes)
            curves = mel.eval("sweepMeshFromCurve -oneNodePerCurve 0;")
            sweepmeshCreator = f"sweepMeshCreator{count}"
            mel.eval(f"setAttr sweepMeshCreator{count}.scaleProfileX 0.3;")
            mel.eval(f"setAttr sweepMeshCreator{count}.interpolationMode 3;")
            mel.eval(f"setAttr sweepMeshCreator{count}.interpolationDistance 0.5;")

            aftermesh = cmds.ls(type='mesh', long=True)
            for mesh in aftermesh: 
                if mesh in premeshes:
                    continue
                else: 
                    cmds.sets(mesh, edit=True, forceElement=sg)
                    sweep.append(mesh)
        except Exception as e:
            print("error occured:", e)

    grp = cmds.group(sweep, n = "Sweeps")

        

