import maya.api.OpenMaya as om
import skinLib as lib
import maya.cmds as mc
import os.path

def checkMaxInfluences(mesh, maxInfs=4):
    skincluster = lib.getSkinCluster(mesh)
    if not skincluster:
        om.MGlobal.displayWarning(f'There is no skin clusters attached to the mesh {mesh}')
        return

    skincluster = skincluster[0]
    weightArray = lib.getSkinweights(skincluster)
    influences, influencesCount = lib.getInfluences(skincluster)
    vertsAboveMaxInfs = []
    #Chop the chunk
    for idx in range(0, len(weightArray), influencesCount):
        infCount = 0
        weightsPerComponent = weightArray[idx:idx + influencesCount]
        for weight in weightsPerComponent:
            if weight > 0:
                infCount += 1
        if infCount > maxInfs:
            #get the influence joint index
            vertsAboveMaxInfs.append(idx // influencesCount)

    fnVertComp = om.MFnSingleIndexedComponent()
    vertComp = fnVertComp.create(om.MFn.kMeshVertComponent)
    fnVertComp.addElements(vertsAboveMaxInfs)
    mSelection = om.MSelectionList()
    mSelection.add(mesh)
    meshDagPath = mSelection.getDagPath(0)
    mSelection.merge(meshDagPath, vertComp)
    selectString = list(mSelection.getSelectionStrings()[1:])
    mc.select(selectString)
    return selectString


def pruneToMaxInfluences(mesh, verts=None, maxInfs=None):
    '''
    takes the remainder of weight from the joints with the smallest weights
    that don't meet the max influences criteria and distributes it (weighted)
    across the remaining joints
    '''
    skinCluster = lib.getSkinClusterFromMesh(mesh)
    if not skinCluster:
        return
    else:
        skinCluster = skinCluster[0]

    skinFn = lib.getMfnSkinCluster(skinCluster)

    # Get max influences from skinCluster if maxInfs parameter is None
    if maxInfs is None:
        maxInfs = mc.skinCluster(skinCluster, query=True, maximumInfluences=True)

    # Add vertex indices to component
    mSelection = om.MSelectionList()
    if verts:
        verts = mc.filterExpand(verts, selectionMask=31)
        if not verts:
            raise RuntimeError(
                "No valid vertices were provided or the selection could not be expanded to valid vertex components.")
        for vert in verts:
            mSelection.add(vert)
        shapeDagPath, vertexComp = mSelection.getComponent(0)
    else:
        # get geometry information
        shapeDagPath, vertexComp = lib.getGeomInfo(skinFn)

    # # Create array of influence indices
    influencesArray = om.MIntArray()
    influenceObjs = skinFn.influenceObjects()
    infCount = len(influenceObjs)
    for index in range(infCount):
        influencesArray.append(index)

    weights = skinFn.getWeights(shapeDagPath, vertexComp, influencesArray)

    # Calculate new weight values
    weightsDict = {}
    for i in range(0, len(weights), infCount):
        for j in range(infCount):
            weightsDict[j] = weights[i + j]
        # weightsDict = {influecneIdx: weight, ...}
        # [(influecneIdx, weights), (influecneIdx, weights)...]
        sortedWeights = sorted(list(weightsDict.items()), key=lambda w: w[1], reverse=True)
        # descending order: [(influecneIdx, weights), (influecneIdx, weights)...]
        sWSum = 0.0
        for item in sortedWeights[:maxInfs]:
            sWSum += float(item[1])
        sumMultiple = (1.0 / sWSum)
        for x in range(infCount):
            sortedWeights[x] = (sortedWeights[x][0], (sortedWeights[x][1] * sumMultiple) * (x < maxInfs))
            weights[i + sortedWeights[x][0]] = sortedWeights[x][1]

    # # Set new skinCluster weights
    skinFn.setWeights(shapeDagPath, vertexComp, influencesArray, weights, False)

    return True


def getSelMeshes():
    nodes = mc.ls(selection=True, type=["transform", "mesh"])
    # avoid duplicates
    selMeshes = set()
    for node in nodes:
        if mc.nodeType(node) == 'transform':
            shapes = mc.listRelatives(node, type="mesh", shapes=True, noIntermediate=True) or []
            selMeshes.update(shapes)
        elif mc.nodeType(node) in "mesh":
            selMeshes.add(node)
    return list(selMeshes)

skinweightIO_plugin = os.path.join(os.path.dirname(__file__), "skinWeightIO.py")

def importExportSkinWeights(meshes=None, doImport=True, outputDir=None, doAncestorSwap=False, replace=[], target=[]):
    if not mc.pluginInfo(skinweightIO_plugin, query=True, loaded=True):
        try:
            mc.loadPlugin(skinweightIO_plugin)
            print(f"Plugin '{skinweightIO_plugin}' loaded successfully.")
        except Exception as e:
            print(f"Failed to load plugin '{skinweightIO_plugin}': {e}")

    if meshes:
        mc.select(meshes)

    meshes = getSelMeshes()

    if not meshes:
        mc.warning("No meshes provided or selected. Please select a mesh to proceed.")
        return

    if not outputDir:
        scenePath = mc.file(query=True, sceneName=True)
        if not scenePath:
            raise RuntimeError("Please save the scene or specify an output path to proceed.")
        outputDir = os.path.dirname(scenePath)

    for mesh in meshes:
        if not doImport:
            outputPath = os.path.join(outputDir, f"{mesh}.wts")
        else:
            outputPath = outputDir
        mc.skinWeightIO(mesh, filename=outputPath, load=doImport, save=not doImport, doAncestorSwap=doAncestorSwap,
                        replace=replace, target=target)