#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DECODIFICADORES DE COLA NATIVA PARA LA 576 (Vogster, licensee 5).

Cada uno lee la cola nativa de una exportacion -- lo que su `Serialize` de C++
escribe DESPUES de las propiedades etiquetadas -- y devuelve la posicion donde
acaba. `census-bytes.py` solo da L3 si acaba EXACTAMENTE en
`SerialOffset + SerialSize`: un decodificador que no cuadra al byte no cuenta.

La secuencia sale del `Serialize` de NUESTRO SDK (867) evaluado con
`Ar.Ver() = 576`; cada puerta se cita con su valor (`Core/Inc/UnObjVer.h`).
Donde el paquete diga otra cosa, **manda el paquete** y se anota aqui.

    python -I cc-studytools/tools/decoders576.py <paquete> <export> [--traza]
"""

import struct
import sys

V = 576


class Desalineado(Exception):
    pass


class L(object):
    """Lector con limite: nada se lee mas alla de `fin`."""

    def __init__(self, d, pos, fin, traza=False):
        self.d, self.p, self.fin, self.traza = d, pos, fin, traza

    def _t(self, que, v=""):
        if self.traza:
            print("   %10d  %-34s %s" % (self.p, que, v))

    def salta(self, n, que="bytes"):
        if n < 0 or self.p + n > self.fin:
            raise Desalineado("%s: %d B se salen en %d (fin %d)" % (que, n, self.p, self.fin))
        self._t(que, "%d B" % n)
        self.p += n

    def i32(self, que="INT"):
        if self.p + 4 > self.fin:
            raise Desalineado("%s: INT se sale en %d" % (que, self.p))
        v = struct.unpack_from("<i", self.d, self.p)[0]
        self._t(que, v)
        self.p += 4
        return v

    def cuenta(self, que, tope=1 << 28):
        n = self.i32(que)
        if n < 0 or n > tope:
            raise Desalineado("%s: cuenta absurda %d en %d" % (que, n, self.p - 4))
        return n

    def tarray(self, que, tam_elem):
        """TArray<T> de POD: cuenta + N*tam."""
        n = self.cuenta(que + ".Num")
        self.salta(n * tam_elem, que)
        return n

    def bulk_array(self, que, tam_esperado=None):
        """TArray::BulkSerialize: ElementSize(4) + Num(4) + Num*ElementSize."""
        es = self.i32(que + ".ElementSize")
        n = self.cuenta(que + ".Num")
        if es < 0 or es > 4096 or (n and es == 0):
            raise Desalineado("%s: ElementSize absurdo %d" % (que, es))
        if tam_esperado is not None and n and es != tam_esperado:
            raise Desalineado("%s: ElementSize %d, se esperaba %d" % (que, es, tam_esperado))
        self.salta(n * es, que)
        return es, n

    def bulk_data(self, que):
        """FUntypedBulkData (UnBulkData.cpp:575): Flags, Count, SizeOnDisk, OffsetInFile [+datos].

        Se autovalida: con los datos EN LINEA, OffsetInFile tiene que ser la posicion actual.
        """
        flags = self.i32(que + ".Flags")
        self.i32(que + ".ElementCount")
        tam = self.i32(que + ".SizeOnDisk")
        off = self.i32(que + ".OffsetInFile")
        if flags & 0x1:                                # BULKDATA_StoreInSeparateFile
            return flags, tam, False
        if off != self.p:
            raise Desalineado("%s: OffsetInFile=%d y estamos en %d" % (que, off, self.p))
        self.salta(tam, que + ".datos")
        return flags, tam, True

    def fstring(self, que):
        n = self.i32(que + ".Len")
        if n >= 0:
            self.salta(n, que)
        else:
            self.salta(-2 * n, que)


# ---------------------------------------------------------------------------
#  StaticMesh  (Engine/Src/UnStaticMesh.cpp:2140, evaluado en 576)
# ---------------------------------------------------------------------------

def _static_mesh_render_data(r, k):
    """FStaticMeshRenderData::Serialize (UnStaticMesh.cpp:1259)."""
    q = "LOD%d" % k
    r.bulk_data(q + ".RawTriangles")
    n = r.cuenta(q + ".Elements.Num", 4096)
    for e in range(n):
        # Material, EnableCollision, OldEnableCollision, bEnableShadowCasting, FirstIndex,
        # NumTriangles, MinVertexIndex, MaxVertexIndex, MaterialIndex = 9 x 4
        r.salta(36, "%s.Element%d" % (q, e))
        r.tarray("%s.Element%d.Fragments" % (q, e), 8)        # 576 >= 514 FRAGMENTINDEX
        # 576 < 618 ADDED_PLATFORMMESHDATA: sin datos de plataforma
    r.i32(q + ".PositionVB.Stride")
    r.i32(q + ".PositionVB.NumVertices")
    r.bulk_array(q + ".PositionVB.Data")
    # 576 < 615 MESH_PAINT_SYSTEM: el buffer heredado (UV + tangentes + color)
    r.i32(q + ".LegacyVB.NumTexCoords")
    r.i32(q + ".LegacyVB.Stride")
    r.i32(q + ".LegacyVB.NumVertices")
    r.i32(q + ".LegacyVB.bUseFullPrecisionUVs")
    r.bulk_array(q + ".LegacyVB.Data")
    # 576 < 686 REMOVED_SHADOW_VOLUMES: FLegacyExtrusionVertexBuffer
    r.i32(q + ".Extrusion.Stride")
    r.i32(q + ".Extrusion.NumVertices")
    r.bulk_array(q + ".Extrusion.Data")
    r.i32(q + ".NumVertices")
    r.bulk_array(q + ".IndexBuffer")
    r.bulk_array(q + ".WireframeIndexBuffer")
    r.bulk_array(q + ".LegacyEdges")                          # 576 < 686
    r.tarray(q + ".LegacyShadowTriangleDoubleSided", 1)       # 576 < 686
    # 576 < 841 CRACK_FREE_DISPLACEMENT: sin AdjacencyIndexBuffer


def static_mesh(d, pos, fin, ctx=None, traza=False):
    r = L(d, pos, fin, traza)
    r.salta(28, "Bounds")                    # FBoxSphereBounds: Origin, BoxExtent, SphereRadius
    r.i32("BodySetup")
    # 576 < 770 COMPACTKDOPSTATICMESH: el arbol heredado = Nodes + Triangles (UnkDOP.h:1693)
    r.bulk_array("LegacykDOP.Nodes")
    r.bulk_array("LegacykDOP.Triangles")
    iv = r.i32("InternalVersion")
    if iv >= 17:                             # 576 < 593 REMOVED_LEGACY_CONTENT_TAGS
        r.tarray("ContentTags", 8)
    # 576 < 823 SOURCE_DATA_COPY, < 859 TAG_MESH_PROXIES: nada
    n = r.cuenta("LODModels.Num", 64)
    for k in range(n):
        _static_mesh_render_data(r, k)
    r.tarray("LODInfo", 0)                   # operator<< no escribe nada al cargar/guardar
    r.salta(12, "ThumbnailAngle")
    r.salta(4, "ThumbnailDistance")
    r.fstring("HighResSourceMeshName")       # 576 >= 532 STATICMESH_VERSION_18
    r.i32("HighResSourceMeshCRC")
    # 576 < 600 INTEGRATED_LIGHTMASS: sin LightingGuid; las demas puertas son > 797
    return r.p


# ---------------------------------------------------------------------------
#  Texture2D  (Engine/Src/Texture.cpp:214 + Texture2D.cpp:732; UnTex.cpp NO se compila,
#  CMakeLists.txt:309). LightMapTexture2D (UnLightMap.cpp:98) no anade nada: su puerta
#  es 616 (VER_LIGHTMAPTEXTURE_VARIABLE) y 576 no llega.
# ---------------------------------------------------------------------------

def texture2d(d, pos, fin, ctx=None, traza=False):
    r = L(d, pos, fin, traza)
    r.bulk_data("SourceArt")                 # UTexture::Serialize
    n = r.cuenta("Mips.Num", 32)
    for k in range(n):                       # FTexture2DMipMap::Serialize (Texture2D.cpp:673)
        r.bulk_data("Mip%d.Data" % k)
        r.i32("Mip%d.SizeX" % k)
        r.i32("Mip%d.SizeY" % k)
    r.salta(16, "TextureFileCacheGuid")      # 576 >= 567 ADDED_TEXTURE_FILECACHE_GUIDS
    # 576 < 674 ADDED_CACHED_IPHONE_DATA: sin mips PVRTC; lo demas es > 674
    return r.p


def sound_node_wave(d, pos, fin, ctx=None, traza=False):
    """USoundNodeWave::Serialize (UnAudioNodes.cpp:982). Las demas plataformas son >= 845."""
    r = L(d, pos, fin, traza)
    for q in ("RawData", "CompressedPCData", "CompressedXbox360Data", "CompressedPS3Data"):
        r.bulk_data(q)
    return r.p


def anim_sequence(d, pos, fin, ctx=None, traza=False):
    """UAnimSequence::Serialize (UnSkeletalAnim.cpp:194).

    576 < 577 NATIVE_RAWANIMDATA_SERIALIZATION: los datos crudos van en las etiquetas
    (`RawAnimData_DEPRECATED`); aqui solo el flujo comprimido: NumBytes + bytes.
    """
    r = L(d, pos, fin, traza)
    n = r.cuenta("CompressedByteStream.NumBytes")
    r.salta(n, "CompressedByteStream")
    return r.p


def light_map(r, q):
    """FLightMap*& (UnLightMap.cpp:2718), en la 576 < 624 MAXCOMPONENT_LIGHTMAP_ENCODING:
    el formato HEREDADO de 4 coeficientes."""
    t = r.i32(q + ".LightMapType")
    if t == 0:
        return
    if t not in (1, 2):
        raise Desalineado("%s: LightMapType %d" % (q, t))
    r.tarray(q + ".LightGuids", 16)              # FLightMap::Serialize
    if t == 1:                                   # FLightMap1D::Serialize (:2385)
        r.i32(q + ".Owner")
        r.bulk_data(q + ".DirectionalSamples")
        r.salta(4 * 12, q + ".LegacyScaleVectors")
        r.bulk_data(q + ".SimpleSamples")
    else:                                        # FLightMap2D::Serialize (:1902)
        r.salta(4 * (4 + 12), q + ".LegacyTextures+ScaleVectors")
        r.salta(8 + 8, q + ".CoordinateScale+Bias")


def static_mesh_component(d, pos, fin, ctx=None, traza=False):
    """UStaticMeshComponent::Serialize (UnStaticMesh.cpp:4875): LODData.
    UPrimitiveComponent::Serialize no escribe nada al cargar/guardar."""
    r = L(d, pos, fin, traza)
    n = r.cuenta("LODData.Num", 64)
    for k in range(n):                           # FStaticMeshComponentLODInfo (UnStaticMesh.h:1767)
        q = "LOD%d" % k
        r.tarray(q + ".ShadowMaps", 4)
        r.tarray(q + ".ShadowVertexBuffers", 4)
        light_map(r, q + ".LightMap")
        # 576 < 615 MESH_PAINT_SYSTEM_ENUM: sin colores de vertice; < 801: sin posiciones
    # 576 < VER_PRESERVE_SMC_VERT_COLORS (801): sin el Dummy
    return r.p


# ---------------------------------------------------------------------------
#  SkeletalMesh  (Engine/Src/UnSkeletalMesh.cpp:2321, Vogster 576 / licensee 5)
#  Vogster adelanto a su 576 las 4 UV y el color (puertas 709/710 en el 867): por eso
#  FRigidSkinVertex = 12+12+32+4+1 = 61 y FSoftSkinVertex = 12+12+32+4+4+4 = 68
#  (UnSkeletalMesh.cpp:958/1010, `bVerticeVogsterAntiguo` en :55). Los 33/40 de
#  `walk-chunks.py` son de ANTES de ese arreglo: el paquete los refuta (4/12, la
#  malla 322 de Characters_Attaches_Gadgets.ccpk: 554 rigidos x 61 cuadran al byte).
# ---------------------------------------------------------------------------

def _static_lod_model(r, k):
    """FStaticLODModel::Serialize (UnSkeletalMesh.cpp:1350)."""
    q = "LOD%d" % k
    r.tarray(q + ".Sections", 2 + 2 + 4 + 2)            # NumTriangles WORD: 576 < 806; sin TriangleSorting (< 599)
    r.bulk_array(q + ".IndexBuffer")                    # MultiSizeIndexContainer: 576 < 806 sin cabecera, WORD
    r.tarray(q + ".LegacyShadowIndices", 2)             # 576 < 686
    r.tarray(q + ".ActiveBoneIndices", 2)
    r.tarray(q + ".LegacyShadowTriangleDoubleSided", 1)
    n = r.cuenta(q + ".Chunks.Num", 4096)
    for c in range(n):                                  # FSkelMeshChunk (UnSkeletalMesh.h:2132)
        qc = "%s.Chunk%d" % (q, c)
        r.i32(qc + ".BaseVertexIndex")
        r.tarray(qc + ".RigidVertices", 61)
        r.tarray(qc + ".SoftVertices", 68)
        r.tarray(qc + ".BoneMap", 2)
        r.i32(qc + ".NumRigidVertices")
        r.i32(qc + ".NumSoftVertices")
        r.i32(qc + ".MaxBoneInfluences")
    r.i32(q + ".Size")
    r.i32(q + ".NumVertices")
    r.tarray(q + ".LegacyEdges", 16)                    # 576 < 686
    r.tarray(q + ".RequiredBones", 1)
    r.bulk_data(q + ".LegacyRawPointIndices")           # 576 < 806: WORD
    # 576 < 709: sin NumTexCoords.  FSkeletalMeshVertexBuffer (UnSkeletalMesh.cpp:221), Vogster:
    r.i32(q + ".GPUSkin.bUseFullPrecisionUVs")          # 576 >= 493
    r.bulk_array(q + ".GPUSkin.VertexData")             # sin posicion empaquetada: 576 < 592
    # 576 < 710: sin colores
    n = r.cuenta(q + ".VertexInfluences.Num", 64)       # 576 >= 534
    for v in range(n):                                  # (UnSkeletalMesh.h:3210): solo Influences en 576
        r.bulk_array("%s.VertexInfluences%d.Influences" % (q, v))


def skeletal_mesh(d, pos, fin, ctx=None, traza=False):
    r = L(d, pos, fin, traza)
    r.salta(28, "Bounds")
    r.tarray("Materials", 4)
    r.salta(12, "Origin")
    r.salta(12, "RotOrigin")
    # FMeshBone: Name 8, Flags 4, BonePos (FQuat 16 + FVector 12), NumChildren 4,
    # ParentIndex 4, BoneColor 4 (576 >= 515 SKELMESH_DRAWSKELTREEMANAGER)
    r.tarray("RefSkeleton", 8 + 4 + 28 + 4 + 4 + 4)
    r.i32("SkeletalDepth")
    r.salta(1, "ByteDeVogster")                         # 576 < 592 y licensee 5
    n = r.cuenta("LODModels.Num", 64)
    for k in range(n):
        _static_lod_model(r, k)
    r.tarray("NameIndexMap", 8 + 4)                     # TMap<FName,INT>
    n = r.cuenta("PerPolyBoneKDOPs.Num", 4096)
    for b in range(n):                                  # FPerPolyBoneCollisionData (UnSkeletalMesh.h:4465)
        r.bulk_array("PerPoly%d.LegacykDOP.Nodes" % b)  # 576 < 770: el arbol heredado
        r.bulk_array("PerPoly%d.LegacykDOP.Triangles" % b)
        r.tarray("PerPoly%d.CollisionVerts" % b, 12)
    # 576 < 609: sin BoneBreak; < 680: sin ClothingAssets; < 797: sin factores de streaming
    return r.p


# ---------------------------------------------------------------------------
#  ShaderCache  (Engine/Src/ShaderCache.cpp: UShaderCache::Load :641, FShaderCache::Load,
#  SerializeShaders :1250). Cada shader y cada mapa de material llevan un SkipOffset
#  ABSOLUTO: el recorrido salta de uno a otro y exige que la cadena sea creciente y
#  caiga dentro del export. **El INTERIOR de cada shader (bytecode D3D compilado) se
#  salta, no se lee**: este L3 es estructural, y se dice.
# ---------------------------------------------------------------------------

def _salta_a(r, destino, que):
    if destino < r.p or destino > r.fin:
        raise Desalineado("%s: SkipOffset %d fuera de [%d, %d]" % (que, destino, r.p, r.fin))
    r.salta(destino - r.p, que + " (salto)")


def shader_cache(d, pos, fin, ctx=None, traza=False):
    r = L(d, pos, fin, traza)
    # 576 < 805: sin ShaderCachePriority.  FShaderCache::Load (576 >= 538 GLOBAL_SHADER_FILE):
    r.salta(1, "Platform")                               # BYTE
    r.tarray("ShaderTypeDummy", 8 + 4)                   # 576 < 796: TMap<FShaderType*,DWORD>
    # 576 < 672: sin cache comprimida.  SerializeShaders:
    n = r.cuenta("NumShaders")
    for k in range(n):
        r.salta(8 + 16, "Shader%d.Type+Id" % k)          # FShaderType* (FName) + FGuid; sin hash (< 796)
        _salta_a(r, r.i32("Shader%d.SkipOffset" % k), "Shader%d" % k)
    r.tarray("VertexFactoryTypeDummy", 8 + 4)            # 538 <= 576 < 796
    n = r.cuenta("NumMaterialShaderMaps")
    for k in range(n):
        r.salta(16, "Map%d.BaseMaterialId" % k)          # FStaticParameterSet (MaterialShared.h)
        r.tarray("Map%d.StaticSwitch" % k, 8 + 4 + 4 + 16)
        r.tarray("Map%d.StaticComponentMask" % k, 8 + 4 * 4 + 4 + 16)
        # 576 < 631: sin NormalParameters; < 714: sin TerrainLayerWeight; < 660: sin versiones
        _salta_a(r, r.i32("Map%d.SkipOffset" % k), "Map%d" % k)
    return r.p


# ---------------------------------------------------------------------------
#  Model (UnModel.cpp:180) y Polys (UnFPoly.cpp:1377) -- la BSP de cada mapa
# ---------------------------------------------------------------------------

def model(d, pos, fin, ctx=None, traza=False):
    r = L(d, pos, fin, traza)
    r.salta(28, "Bounds")
    r.bulk_array("Vectors")
    r.bulk_array("Points")
    r.bulk_array("Nodes")
    # FBspSurf (UnModel.cpp:40): Material, PolyFlags, pBase, vNormal, vTextureU, vTextureV,
    # iBrushPoly, Actor (8 x 4) + Plane 16 + ShadowMapScale 4 + LightingChannels 4; < 600 sin iLightmassIndex
    r.i32("Surfs.Owner")                         # TTransArray: el Owner va delante (medido: = el propio Model)
    r.tarray("Surfs", 8 * 4 + 16 + 4 + 4)
    r.bulk_array("Verts")                        # el ElementSize va en el fichero (GetSizeForBulkSerialization)
    r.i32("NumSharedSides")
    nz = r.i32("NumZones")
    if nz < 0 or nz > 64:                        # FBspNode::MAX_ZONES = 64
        raise Desalineado("NumZones absurdo %d" % nz)
    r.salta(nz * (4 + 8 + 8 + 4), "Zones")       # FZoneProperties (UnModel.cpp:149)
    r.i32("Polys")
    r.bulk_array("LeafHulls")
    r.bulk_array("Leaves")
    r.i32("RootOutside")
    r.i32("Linked")
    r.bulk_array("PortalNodes")
    r.bulk_array("LegacyEdges")                  # 576 < 686
    r.i32("NumUniqueVertices")
    r.bulk_array("VertexBuffer")                 # FModelVertexBuffer (UnModelRender.cpp:43)
    # 576 < 600: sin LightingGuid ni LightmassSettings
    return r.p


def polys(d, pos, fin, ctx=None, traza=False):
    r = L(d, pos, fin, traza)
    n = r.cuenta("DbNum")
    r.i32("DbMax")
    r.i32("ElementOwner")
    for k in range(n):                           # FPoly (UnModel.cpp:73)
        q = "Poly%d" % k
        r.salta(4 * 12, q + ".Base+Normal+TextureU+TextureV")
        r.tarray(q + ".Vertices", 12)
        # PolyFlags 4, Actor 4, ItemName 8, Material 4, iLink 4, iBrushPoly 4,
        # ShadowMapScale 4, LightingChannels 4
        r.salta(4 + 4 + 8 + 4 + 4 + 4 + 4 + 4, q + ".resto")
        # 576 < 600: sin LightmassSettings; 576 < 606: sin puntero de ruleset
    return r.p


DECODIFICADORES = {
    "Model": model,
    "Polys": polys,
    "ShaderCache": shader_cache,
    "SkeletalMesh": skeletal_mesh,
    "StaticMeshComponent": static_mesh_component,
    "SoundNodeWave": sound_node_wave,
    "AnimSequence": anim_sequence,
    "StaticMesh": static_mesh,
    "Texture2D": texture2d,
    "LightMapTexture2D": texture2d,
    "ShadowMapTexture2D": texture2d,
    "CaptSpriteTexture2D": texture2d,
}


def main():
    import importlib.util
    import os
    aqui = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("cb", os.path.join(aqui, "census-bytes.py"))
    cb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cb)
    ruta, k = sys.argv[1], int(sys.argv[2])
    import package
    p = package.lee_paquete(ruta)
    d = open(ruta, "rb").read()
    x = p["exports"][k]
    flags = cb.flags_de_exports(d, p)
    clase = package.clase_de(p, x)
    ini, fin = x["off"], x["off"] + x["tam"]
    # El prefijo de componente depende de la jerarquia: la MISMA logica que el censo (n.o 89).
    import glob
    raiz = os.path.dirname(os.path.abspath(ruta))
    while raiz and not glob.glob(os.path.join(raiz, "Engine.u")) and os.path.dirname(raiz) != raiz:
        raiz = os.path.dirname(raiz)
    sup = cb.jerarquia_de_los_u(sorted(glob.glob(os.path.join(raiz, "*.u"))))
    pos = cb.prefijo(d, ini, fin, p, flags, k, cb.desciende_de(sup, clase, "Component"))
    pos = cb.recorre_tags(d, pos, fin, p["nombres"], p["nombres"].index("None"))
    print("%s export %d (%s): %d..%d, cola nativa desde %d (%d B)" % (ruta, k, clase, ini, fin, pos, fin - pos))
    try:
        q = DECODIFICADORES[clase](d, pos, fin, None, traza="--traza" in sys.argv)
        print("acaba en %d: %s" % (q, "EXACTO" if q == fin else "SOBRAN %d B" % (fin - q)))
    except Desalineado as ex:
        print("DESALINEADO: %s" % ex)


if __name__ == "__main__":
    sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
    main()
