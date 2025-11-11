import maya.cmds as mc
import maya.api.OpenMaya as om
import maya.api.OpenMayaAnim as oma

def getMOject(node):
    selectionList = om.MSelectionList()
    selectionList.add(node)
    selectionList.getDependNode(0)
    return selectionList.getDependNode(0)

def getMfnSkinCluster(skincluster):
    """
        Args:
            skincluster (str): name of the skin cluster

        Returns (MFn SkinCluster): function set for the specified skin cluster

    """
    mObject = getMOject(skincluster)
    mfnSkinCluster = oma.MFnSkinCluster(mObject)
    return mfnSkinCluster


def getSkinClusterFromMesh(mesh):
    # List all history connections of the mesh
    history = mc.listHistory(mesh)

    skincluster = mc.ls(history, type='skinCluster')

    if skincluster:
        return skincluster
    else:
        print(f"No skin cluster found for mesh: {mesh}")
        return None


def detachSkincluster(nodes):
    """
    Detach the skin weights on nodes if it has any skinClusters.
    Return detached skinned meshes
    """

    detachedSkins = []

    for node in nodes:
        aSkinCluster = getSkinClusterFromMesh(node)

        if aSkinCluster:
            mc.skinCluster(aSkinCluster, edit=True, unbind=True)

            detachedSkins.append(node)

    if detachedSkins:
        print('Detached %s skin weights: %s' % (len(detachedSkins), detachedSkins))

    return detachedSkins


def getInfluences(skincluster):
    """
     Args:
            skincluster (str): name of the skin cluster

     influences (list): list of influences objects, mainly the joints which affect the skin cluster
    """
    mfnSkinCluster = getMfnSkinCluster(skincluster)
    influences = [inf.partialPathName() for inf in mfnSkinCluster.influenceObjects()]
    return influences, influences.__len__()


def getGeomInfo(mfnSkinCluster):

    #Returns the DAG path of the specified output geometry
    shapeNodeDagPath = mfnSkinCluster.getPathAtIndex(0)
    meshNode = shapeNodeDagPath.node()
    meshVerItFn = om.MItMeshVertex(meshNode)
    indices = range(meshVerItFn.count())
    """
    This function set allows you to create, edit, and query single indexed components. 
    Single indexed components store 1 dimensional index values.
    """
    singleIdComp = om.MFnSingleIndexedComponent()
    #Create a single indexed component of the given type.
    vertexComp = singleIdComp.create(om.MFn.kMeshVertComponent)
    #Add the specified elements to the component.[in] the array of element indices to be added
    singleIdComp.addElements(indices)
    return shapeNodeDagPath,vertexComp



def getSkinweights(skincluster, influences=None):
    mfnSkinCluster = getMfnSkinCluster(skincluster)
    meshDagPath, vertexComp = getGeomInfo(mfnSkinCluster)
    # get the weights
    if not influences:
        weightsArray, influencesCount = mfnSkinCluster.getWeights(meshDagPath, vertexComp)
    else:
        influencesArray = om.MIntArray()
        influenceObjects = mfnSkinCluster.influenceObjects()
        influencesPartialNames = [influenceObject.partialPathName() for influenceObject in influenceObjects]
        for inf in influences:
            index = influencesPartialNames.index(inf)
            influencesArray.append(index)
        weightsArray = mfnSkinCluster.getWeights(meshDagPath, vertexComp, influencesArray)
    return weightsArray


def setSkinweights(skincluster, weightsArray):
    mfnSkinCluster = getMfnSkinCluster(skincluster)
    meshDagPath, vertexComp = getGeomInfo(mfnSkinCluster)
    # get bound geometry information
    _, influencesCount = getInfluences(skincluster)
    infIndexes = om.MIntArray()
    for index in range(influencesCount):
        infIndexes.append(index)

    weightsArray = om.MDoubleArray(weightsArray)
    oldWeights = mfnSkinCluster.setWeights(meshDagPath, vertexComp, infIndexes, weightsArray,
                                           normalize=True, returnOldWeights=True)
    return oldWeights

































