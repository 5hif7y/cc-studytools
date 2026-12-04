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


# ---------------------------------------------------------------------------
#  Tipos del guion (Core/Src/UnClass.cpp, UnProp.cpp, UnCoreNative.cpp) en la 576
#  576 < 756 VER_MOVED_SUPERFIELD_TO_USTRUCT: SuperField va en UField, tras Next.
#  576 < 639 VER_USTRUCT_SERIALIZE_ONDISK_SCRIPTSIZE: no hay ScriptStorageSize.
#  HIPOTESIS (4/12): en disco el bytecode mide lo mismo que en memoria (32 bits:
#  referencia 4 B, FName 8 B), asi que basta saltar ScriptBytecodeSize. Si fuera
#  falso, ninguna Function acabaria al byte.
# ---------------------------------------------------------------------------

def _field(r):
    r.i32("UField.Next")
    r.i32("UField.SuperField")                   # 576 < 756


def _struct(r):
    _field(r)
    r.i32("UStruct.ScriptText")
    r.i32("UStruct.Children")
    r.i32("UStruct.CppText")
    r.i32("UStruct.Line")
    r.i32("UStruct.TextPos")
    n = r.cuenta("UStruct.ScriptBytecodeSize")
    r.salta(n, "UStruct.Script")


def _state_tail(r):
    r.salta(16, "UState.ProbeMask+IgnoreMask")   # 576 < 691: 8 + 8
    r.salta(2, "UState.LabelTableOffset")
    r.i32("UState.StateFlags")
    r.tarray("UState.FuncMap", 12)               # TMap<FName,UFunction*>


def function(d, pos, fin, ctx=None, traza=False):
    r = L(d, pos, fin, traza)
    _struct(r)
    r.salta(2, "iNative")
    r.salta(1, "OperPrecedence")
    flags = r.i32("FunctionFlags")
    if flags & 0x40:                             # FUNC_Net
        r.salta(2, "RepOffset")
    r.salta(8, "FriendlyName")
    return r.p


def state(d, pos, fin, ctx=None, traza=False):
    r = L(d, pos, fin, traza)
    _struct(r)
    _state_tail(r)
    return r.p


def uclass(d, pos, fin, ctx=None, traza=False):
    """UClass::Serialize (UnClass.cpp:2651) en la 576: sin DontSortCategories (< 603),
    sin DLLBindName (< 655), sin ClassGroupNames ni ClassHeaderFilename (< 789)."""
    r = L(d, pos, fin, traza)
    _struct(r)
    _state_tail(r)
    r.i32("ClassFlags")
    r.i32("ClassWithin")
    r.salta(8, "ClassConfigName")
    r.tarray("ComponentNameToDefaultObjectMap", 12)
    r.tarray("Interfaces", 8)
    r.tarray("HideCategories", 8)
    r.tarray("AutoExpandCategories", 8)
    r.tarray("AutoCollapseCategories", 8)
    r.i32("ClassDefaultObject")
    return r.p


def script_struct(d, pos, fin, ctx=None, traza=False):
    """UScriptStruct::Serialize (UnClass.cpp:1825): StructFlags + defaults ETIQUETADOS."""
    r = L(d, pos, fin, traza)
    _struct(r)
    r.i32("StructFlags")
    if ctx is None or "tags" not in ctx:
        raise Desalineado("ScriptStruct: hace falta el recorredor de etiquetas")
    return ctx["tags"](r.p)


def uenum(d, pos, fin, ctx=None, traza=False):
    r = L(d, pos, fin, traza)
    _field(r)
    r.tarray("Names", 8)
    return r.p


def uconst(d, pos, fin, ctx=None, traza=False):
    r = L(d, pos, fin, traza)
    _field(r)
    r.fstring("Value")
    return r.p


def _propiedad(extra):
    """UProperty::Serialize (UnProp.cpp:145) + `extra` referencias de la subclase."""
    def dec(d, pos, fin, ctx=None, traza=False):
        r = L(d, pos, fin, traza)
        _field(r)
        r.i32("ArrayDim")
        lo = r.i32("PropertyFlags.lo")
        r.i32("PropertyFlags.hi")
        r.salta(8, "Category")
        r.i32("ArraySizeEnum")
        if lo & 0x20:                            # CPF_Net
            r.salta(2, "RepOffset")
        for i in range(extra):
            r.i32("ref%d" % i)
        return r.p
    return dec


# ---------------------------------------------------------------------------
#  Componentes y fisica
# ---------------------------------------------------------------------------

def decal_component(d, pos, fin, ctx=None, traza=False):
    """UDecalComponent::Serialize (DecalComponent.cpp:1538) + FStaticReceiverData
    (DecalRenderData.cpp:403) en la 576: sin ShadowMap1D (< 666), sin Data (< 621),
    sin InstanceIndex (< 665)."""
    r = L(d, pos, fin, traza)
    n = r.cuenta("NumStaticReceivers", 1 << 16)
    for k in range(n):
        q = "Receiver%d" % k
        r.i32(q + ".Component")
        r.bulk_array(q + ".Vertices")
        r.bulk_array(q + ".Indices")
        r.i32(q + ".NumTriangles")
        light_map(r, q + ".LightMap1D")
    return r.p


def rb_body_setup(d, pos, fin, ctx=None, traza=False):
    """URB_BodySetup::Serialize (UnPhysAsset.cpp:591): TArray<FKCachedConvexData>."""
    r = L(d, pos, fin, traza)
    n = r.cuenta("PreCachedPhysData.Num", 1 << 16)
    for k in range(n):
        m = r.cuenta("Data%d.CachedConvexElements.Num" % k, 1 << 16)
        for j in range(m):
            r.bulk_array("Data%d.Elem%d" % (k, j))
    return r.p


def light_component(d, pos, fin, ctx=None, traza=False):
    """ULightComponent::Serialize (LightComponent.cpp:413), 576 < 829: dos TArray<FConvexVolume>
    obsoletos."""
    r = L(d, pos, fin, traza)
    for q in ("Dummy", "Dummy2"):
        n = r.cuenta(q + ".Num", 1 << 16)
        for k in range(n):                       # FConvexVolume (ConvexVolume.cpp:465)
            r.tarray("%s%d.Planes" % (q, k), 16)
            r.tarray("%s%d.PermutedPlanes" % (q, k), 16)
    return r.p


def seqact_interp(d, pos, fin, ctx=None, traza=False):
    """USeqAct_Interp::Serialize (UnInterpolation.cpp:2649): SavedActorTransforms,
    TMap<AActor*,FSavedTransform> = clave 4 + FVector 12 + FRotator 12."""
    r = L(d, pos, fin, traza)
    r.tarray("SavedActorTransforms", 28)
    return r.p


# ---------------------------------------------------------------------------
#  Materiales  (Engine/Src/MaterialShared.cpp:1949 FMaterial::Serialize, en la 576)
#  Las expresiones uniformes son `[FName tipo][Serialize del tipo]` (:1104). La tabla
#  sale de los Serialize de MaterialShared.cpp; TransformRange es la adicion de Vogster.
#  576 < 656: texturas como referencia a objeto (4 B), no como indice.
# ---------------------------------------------------------------------------

_EXPR = {
    "FMaterialUniformExpressionTime": "",
    "FMaterialUniformExpressionRealTime": "",
    "FMaterialUniformExpressionConstant": "16 1",
    "FMaterialUniformExpressionVectorParameter": "8 16",
    "FMaterialUniformExpressionScalarParameter": "8 4",
    "FMaterialUniformExpressionSine": "e 4",
    "FMaterialUniformExpressionSquareRoot": "e",
    "FMaterialUniformExpressionLength": "e",
    "FMaterialUniformExpressionFoldedMath": "e e 1",
    "FMaterialUniformExpressionPeriodic": "e",
    "FMaterialUniformExpressionAppendVector": "e e 4",
    "FMaterialUniformExpressionMin": "e e",
    "FMaterialUniformExpressionMax": "e e",
    "FMaterialUniformExpressionClamp": "e e e",
    "FMaterialUniformExpressionFloor": "e",
    "FMaterialUniformExpressionCeil": "e",
    "FMaterialUniformExpressionFrac": "e",
    "FMaterialUniformExpressionFmod": "e e",
    "FMaterialUniformExpressionAbs": "e",
    "FMaterialUniformExpressionTransformRange": "e e e e e",
    "FMaterialUniformExpressionTexture": "4",
    "FMaterialUniformExpressionTextureParameter": "8 4",
    "FMaterialUniformExpressionFlipBookTextureParameter": "4",   # sin Serialize propio: el de Texture (:3081)
}


def _expr(r, nombres, hondo=0):
    if hondo > 64:
        raise Desalineado("expresion demasiado honda en %d" % r.p)
    i = r.i32("Expr.Tipo")
    r.i32("Expr.Tipo.Num")
    if not (0 <= i < len(nombres)) or nombres[i] not in _EXPR:
        raise Desalineado("tipo de expresion desconocido (%r) en %d"
                          % (nombres[i] if 0 <= i < len(nombres) else i, r.p - 8))
    for t in _EXPR[nombres[i]].split():
        if t == "e":
            _expr(r, nombres, hondo + 1)
        else:
            r.salta(int(t), nombres[i])


def _material_resource(r, nombres, q):
    n = r.cuenta(q + ".CompileErrors.Num", 1 << 16)
    for k in range(n):
        r.fstring(q + ".CompileErrors")
    r.tarray(q + ".TextureDependencyLengthMap", 8)
    r.i32(q + ".MaxTextureDependencyLength")
    r.salta(16, q + ".Id")
    r.i32(q + ".NumUserTexCoords")
    for lista in ("PixelVector", "PixelScalar", "Pixel2DTexture", "CubeTexture"):  # < 656
        n = r.cuenta(q + "." + lista + ".Num", 1 << 16)
        for k in range(n):
            _expr(r, nombres)
    r.i32(q + ".bUsesSceneColor")
    r.i32(q + ".bUsesSceneDepth")
    r.i32(q + ".bUsesDynamicParameter")          # >= 558; LightmapUVs (645) y VS (647) no
    r.i32(q + ".UsingTransforms")
    r.tarray(q + ".TextureLookups", 16)          # >= 506: UScale + VScale
    r.i32(q + ".DroppedFallbackComponents")
    # FMaterialResource: sin BlendModeOverride (< 853)


def _static_parameter_set(r, q):
    """FStaticParameterSet::Serialize (MaterialShared.h:1772) en la 576."""
    r.salta(16, q + ".BaseMaterialId")
    r.tarray(q + ".StaticSwitchParameters", 32)
    r.tarray(q + ".StaticComponentMaskParameters", 44)


def material(d, pos, fin, ctx=None, traza=False):
    """UMaterial::Serialize (Material.cpp:1304): un recurso (sin QualityMask, < 858)
    + el recurso SM2 heredado (< 711)."""
    r = L(d, pos, fin, traza)
    _material_resource(r, ctx["nombres"], "SM3")
    _material_resource(r, ctx["nombres"], "SM2")
    return r.p


def material_instance(d, pos, fin, ctx=None, traza=False):
    """UMaterialInstance::Serialize (MaterialInstance.cpp:1527) con
    bHasStaticPermutationResource: (recurso + parametros) x2, el segundo el SM2 (< 711).
    Si la instancia no tiene permutacion estatica no hay cola y ya es L3 sin esto."""
    r = L(d, pos, fin, traza)
    _material_resource(r, ctx["nombres"], "SM3")
    _static_parameter_set(r, "SM3.Static")
    _material_resource(r, ctx["nombres"], "SM2")
    _static_parameter_set(r, "SM2.Static")
    return r.p


def _cached_convex(r, q):
    n = r.cuenta(q + ".CachedConvexElements.Num", 1 << 16)
    for j in range(n):
        r.bulk_array("%s.Elem%d" % (q, j))


def brush_component(d, pos, fin, ctx=None, traza=False):
    """UBrushComponent::Serialize (UnBrushComponent.cpp:471): FKCachedConvexData."""
    r = L(d, pos, fin, traza)
    _cached_convex(r, "CachedPhysBrushData")
    return r.p


def speedtree_component(d, pos, fin, ctx=None, traza=False):
    """USpeedTreeComponent::Serialize (SpeedTreeComponent.cpp:1567), < SPEEDTREE_5: 4 lightmaps."""
    r = L(d, pos, fin, traza)
    for q in ("Branch", "Frond", "LeafCard", "Billboard"):
        light_map(r, q + "LightMap")
    return r.p


def model_component(d, pos, fin, ctx=None, traza=False):
    """UModelComponent::Serialize (UnModelComponent.cpp:159) + FModelElement (:18)."""
    r = L(d, pos, fin, traza)
    r.i32("Model")
    r.i32("ZoneIndex")
    n = r.cuenta("Elements.Num", 1 << 16)
    for k in range(n):
        q = "Element%d" % k
        light_map(r, q + ".LightMap")
        r.i32(q + ".Component")
        r.i32(q + ".Material")
        r.tarray(q + ".Nodes", 2)
        r.tarray(q + ".ShadowMaps", 4)
        r.tarray(q + ".IrrelevantLights", 16)
    r.salta(2, "ComponentIndex")
    r.tarray("Nodes", 2)
    return r.p


def sound_cue(d, pos, fin, ctx=None, traza=False):
    """USoundCue::Serialize (UnAudioNodes.cpp:203): EditorData = TMap<USoundNode*,
    FSoundNodeEditorData{NodePosX, NodePosY}> = 12 B por par."""
    r = L(d, pos, fin, traza)
    r.tarray("EditorData", 12)
    return r.p


def level(d, pos, fin, ctx=None, traza=False):
    """ULevelBase::Serialize + ULevel::Serialize (UnLevel.cpp:53/320) en la 576:
    sin DynamicTextureInstances (< 797), sin APEX (< 681), sin ConvexBSP (< 690),
    SIN Pylons aunque 576 >= 585 (manda el paquete), sin CoverGuidRefs (< 798), sin luz precalculada (< 607)."""
    r = L(d, pos, fin, traza)
    r.i32("Actors.Owner")                        # TTransArray
    r.tarray("Actors", 4)
    for q in ("Protocol", "Host", "Map", "Portal"):  # FURL (UnURL.cpp:79)
        r.fstring("URL." + q)
    n = r.cuenta("URL.Op.Num", 1 << 16)
    for k in range(n):
        r.fstring("URL.Op")
    r.i32("URL.Port")
    r.i32("URL.Valid")
    r.i32("Model")
    r.tarray("ModelComponents", 4)
    r.tarray("GameSequences", 4)
    n = r.cuenta("TextureToInstancesMap.Num", 1 << 20)
    for k in range(n):
        r.i32("Texture")
        r.tarray("Instances", 20)                # FSphere + TexelFactor
    r.bulk_array("CachedPhysBSPData")
    r.tarray("CachedPhysSMDataMap", 20)          # clave + Scale3D + CachedDataIndex
    n = r.cuenta("CachedPhysSMDataStore.Num", 1 << 20)
    for k in range(n):
        _cached_convex(r, "SMDataStore%d" % k)
    r.tarray("CachedPhysPerTriSMDataMap", 20)
    n = r.cuenta("CachedPhysPerTriSMDataStore.Num", 1 << 20)
    for k in range(n):
        r.bulk_array("PerTriStore%d" % k)
    r.i32("CachedPhysBSPDataVersion")
    r.i32("CachedPhysSMDataVersion")
    r.tarray("ForceStreamTextures", 8)
    r.salta(8, "NavListStart+End")
    r.salta(8, "CoverListStart+End")
    # Pylons (VER_PYLONLIST_IN_ULEVEL = 585 en el 867) NO estan: el paquete lo dice --
    # tras CoverList solo queda el INT de CrossLevelActors (EntryLevel.ccmap, export 133).
    r.tarray("CrossLevelActors", 4)
    return r.p


# ---------------------------------------------------------------------------
#  La cola final (4/12): clases con pocos bytes pero cuya forma hay que conocer
# ---------------------------------------------------------------------------

def _fmap_fstring(r, q, valor):
    """TMap<FString, X>: cuenta + (FString + valor de `valor` bytes)."""
    n = r.cuenta(q + ".Num", 1 << 22)
    for k in range(n):
        r.fstring(q + ".Key")
        r.salta(valor, q + ".Value")


def persistent_cooker_data(d, pos, fin, ctx=None, traza=False):
    """UPersistentCookerData::Serialize en la 576 -- NO el del 867, que tiene 14 campos:
    el de bm (`Editor/Src/UnContentCookers.cpp`), que tiene 6. FCookedBulkDataInfo =
    4 INT + FName = 24; FCookedTextureFileCacheInfo = FGuid + FName + DOUBLE = 32."""
    r = L(d, pos, fin, traza)
    _fmap_fstring(r, "CookedBulkDataInfoMap", 24)
    _fmap_fstring(r, "FilenameToTimeMap", 8)
    _fmap_fstring(r, "TextureFileCacheWaste", 4)
    # Vogster: 4 B que bm no tiene, entre la Waste y el DOUBLE. En el unico export del
    # corpus valen 0 -- con toda probabilidad la cuenta de un TMap vacio, pero con 0
    # elementos el tipo del elemento NO se puede saber. Se acepta solo si es 0.
    if r.i32("Vogster.TMapVacio?") != 0:
        raise Desalineado("el campo de Vogster tras TextureFileCacheWaste no es 0")
    r.salta(8, "LastNonSeekfreeCookTime")
    _fmap_fstring(r, "FilenameToCookedVersion", 4)
    _fmap_fstring(r, "CookedTextureFileCacheInfoMap", 32)
    return r.p


def _convex_elem(r, q):
    """FKConvexElem (UnPhysPublic.h:643)."""
    r.tarray(q + ".VertexData", 12)
    r.tarray(q + ".PermutedVertexData", 16)
    r.tarray(q + ".FaceTriData", 4)
    r.tarray(q + ".EdgeDirections", 12)
    r.tarray(q + ".FaceNormalDirections", 12)
    r.tarray(q + ".FacePlaneData", 16)
    r.salta(25, q + ".ElemBox")                  # FBox: Min + Max + IsValid(BYTE)


def fractured_static_mesh(d, pos, fin, ctx=None, traza=False):
    """UFracturedStaticMesh::Serialize (UnFracturedStaticMesh.cpp:125): UStaticMesh y
    despues lo suyo; todas sus puertas (517..557) son <= 576."""
    p = static_mesh(d, pos, fin, ctx, traza)
    r = L(d, p, fin, traza)
    r.i32("SourceStaticMesh")
    n = r.cuenta("Fragments.Num", 1 << 16)
    for k in range(n):                           # FFragmentInfo (UnFracturedStaticMesh.h:68)
        q = "Fragment%d" % k
        r.salta(12, q + ".Center")
        _convex_elem(r, q + ".ConvexHull")
        r.salta(28, q + ".Bounds")
        r.tarray(q + ".Neighbours", 1)
        r.salta(12, q + ".bCanBeDestroyed+bRootFragment+bNeverSpawnPhysicsChunk")
        r.salta(12, q + ".AverageExteriorNormal")
        r.tarray(q + ".NeighbourDims", 4)
    r.i32("CoreFragmentIndex")
    r.i32("InteriorElementIndex")
    r.salta(12 * 4, "CoreMeshScale3D+Offset+Rotation+PlaneBias")
    r.salta(4, "NonCriticalBuildVersion+Licensee")   # 2 WORD
    return r.p


def speedtree(d, pos, fin, ctx=None, traza=False):
    """USpeedTree::Serialize (SpeedTree.cpp:1028), 576 < SPEEDTREE_5: NumBytes + el .spt
    del SDK de SpeedTree, que el motor salta. Su interior es formato propietario."""
    r = L(d, pos, fin, traza)
    n = r.cuenta("NumBytes")
    r.salta(n, "SpeedTree.spt")
    return r.p


def font(d, pos, fin, ctx=None, traza=False):
    """UFont::Serialize (UnFont.cpp:19), 576 >= 511: CharRemap = TMap<WORD,WORD>."""
    r = L(d, pos, fin, traza)
    r.tarray("CharRemap", 4)
    return r.p


def world(d, pos, fin, ctx=None, traza=False):
    """UWorld::Serialize (UnWorld.cpp): con PersistentFaceFXAnimSet (>= 575), sin
    DecalManager (>= 496); FLevelViewportInfo = 12 + 12 + 4."""
    r = L(d, pos, fin, traza)
    r.i32("PersistentLevel")
    r.i32("PersistentFaceFXAnimSet")
    r.salta(4 * 28, "EditorViews[4]")
    r.i32("SaveGameSummary")
    r.tarray("ExtraReferencedObjects", 4)
    return r.p


def _solo_tarrays(*campos):
    def dec(d, pos, fin, ctx=None, traza=False):
        r = L(d, pos, fin, traza)
        for q, t in campos:
            r.tarray(q, t)
        return r.p
    return dec


def _solo_refs(n):
    def dec(d, pos, fin, ctx=None, traza=False):
        r = L(d, pos, fin, traza)
        for k in range(n):
            r.i32("ref%d" % k)
        return r.p
    return dec


def ui_dynamic_field_provider(d, pos, fin, ctx=None, traza=False):
    """UUIDynamicFieldProvider::Serialize (UnUIDataStores.cpp), 576 >= 503:
    TMap<FName, TMap<FName, TArray<FString>>>."""
    r = L(d, pos, fin, traza)
    n = r.cuenta("PersistentCollectionData.Num", 1 << 16)
    for k in range(n):
        r.salta(8, "Field")
        m = r.cuenta("Columnas.Num", 1 << 16)
        for j in range(m):
            r.salta(8, "Columna")
            s = r.cuenta("Valores.Num", 1 << 20)
            for i in range(s):
                r.fstring("Valor")
    return r.p


def shadow_map_1d(d, pos, fin, ctx=None, traza=False):
    """UShadowMap1D::Serialize (UnShadowMap.cpp): Samples (TResourceArray) + LightGuid."""
    r = L(d, pos, fin, traza)
    r.tarray("Samples", 4)                       # el paquete: TArray<FLOAT> simple, no bulk
    r.salta(16, "LightGuid")
    return r.p


def fluid_surface_component(d, pos, fin, ctx=None, traza=False):
    """UFluidSurfaceComponent::Serialize, 576 >= 546: LightMap."""
    r = L(d, pos, fin, traza)
    light_map(r, "LightMap")
    return r.p


def texture_base(d, pos, fin, ctx=None, traza=False):
    """UTexture::Serialize (Texture.cpp:214): solo SourceArt. Para las texturas sin
    Serialize propio (TextureCube, TextureRenderTarget*)."""
    r = L(d, pos, fin, traza)
    r.bulk_data("SourceArt")
    return r.p


def _terrain_material_resource(r, nombres, q):
    """FTerrainMaterialResource (UnTerrainRender.cpp:785) en la 576: FMaterialResource +
    Terrain + Mask{NumBits, QWORD BitMask} + MaterialIds; sin LightingGuid (< 600) ni
    bEnableSpecular (< 815)."""
    _material_resource(r, nombres, q)
    r.i32(q + ".Terrain")
    r.salta(12, q + ".Mask")
    r.tarray(q + ".MaterialIds", 16)


def terrain(d, pos, fin, ctx=None, traza=False):
    """ATerrain::Serialize (UnTerrain.cpp:2055) en la 576 (>= 501, < 711, 504..713)."""
    r = L(d, pos, fin, traza)
    r.tarray("Heights", 2)
    r.tarray("InfoData", 1)
    n = r.cuenta("AlphaMaps.Num", 1 << 16)
    for k in range(n):
        r.tarray("AlphaMap%d.Data" % k, 1)
    r.tarray("WeightedTextureMaps", 4)
    for q in ("SM3", "SM2"):
        n = r.cuenta(q + ".CachedMaterials.Num", 1 << 12)
        for k in range(n):
            _terrain_material_resource(r, ctx["nombres"], "%s.Mat%d" % (q, k))
    r.tarray("TEMP_CachedDisplacements", 1)
    r.salta(4, "TEMP_MaxCollisionDisplacement")
    return r.p


def terrain_component(d, pos, fin, ctx=None, traza=False):
    """UTerrainComponent::Serialize (UnTerrain.cpp:4291): FTerrainBVNode = FBox(25) +
    bIsLeaf(4) + 4 WORD (indices o FTerrainSubRegion, 8 B en los dos casos)."""
    r = L(d, pos, fin, traza)
    r.tarray("CollisionVertices", 12)
    r.tarray("BVTree.Nodes", 37)
    r.tarray("PatchBounds", 12)
    light_map(r, "LightMap")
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
    "Function": function,
    "State": state,
    "Class": uclass,
    "ScriptStruct": script_struct,
    "Enum": uenum,
    "Const": uconst,
    "IntProperty": _propiedad(0),
    "FloatProperty": _propiedad(0),
    "BoolProperty": _propiedad(0),
    "StrProperty": _propiedad(0),
    "NameProperty": _propiedad(0),
    "ByteProperty": _propiedad(1),
    "ObjectProperty": _propiedad(1),
    "ComponentProperty": _propiedad(1),
    "InterfaceProperty": _propiedad(1),
    "StructProperty": _propiedad(1),
    "ArrayProperty": _propiedad(1),
    "ClassProperty": _propiedad(2),
    "MapProperty": _propiedad(2),
    "DelegateProperty": _propiedad(2),
    "DecalComponent": decal_component,
    "RB_BodySetup": rb_body_setup,
    "LightComponent": light_component,
    "SeqAct_Interp": seqact_interp,
    "Material": material,
    "MaterialInstance": material_instance,
    "BrushComponent": brush_component,
    "SpeedTreeComponent": speedtree_component,
    "ModelComponent": model_component,
    "SoundCue": sound_cue,
    "Level": level,
    "PersistentCookerData": persistent_cooker_data,
    "FracturedStaticMesh": fractured_static_mesh,
    "SpeedTree": speedtree,
    "Font": font,
    "World": world,
    "PhysicsAssetInstance": _solo_tarrays(("CollisionDisableTable", 12)),
    "GuidCache": _solo_tarrays(("PackageGuidMap", 24)),
    "ObjectRedirector": _solo_refs(1),
    # UI de la 576: su Serialize no esta en el 867, sale de bm (UnUIStyles.cpp, UnUIPrefab.cpp)
    "UIStyle": _solo_tarrays(("StateDataMap", 8)),
    "UISkin": _solo_tarrays(("CursorMap", 20)),          # FName + {FName Style, UTexture*}
    "UIPrefabInstance": _solo_tarrays(("ArchetypeToInstanceMap", 8), ("PI_ObjectMap", 8)),
    "PrefabInstance": _solo_tarrays(("ArchetypeToInstanceMap", 8), ("PI_ObjectMap", 8)),
    "UIDynamicFieldProvider": ui_dynamic_field_provider,
    "ShadowMap1D": shadow_map_1d,
    "FluidSurfaceComponent": fluid_surface_component,
    "Texture": texture_base,
    "Terrain": terrain,
    "TerrainComponent": terrain_component,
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
        dec, c = None, clase
        while c and dec is None:
            dec = DECODIFICADORES.get(c)
            c = sup.get(c)
        nn = p["nombres"].index("None")
        ctx = {"p": p, "k": k, "nombres": p["nombres"],
               "tags": lambda q0: cb.recorre_tags(d, q0, fin, p["nombres"], nn)}
        q = dec(d, pos, fin, ctx, traza="--traza" in sys.argv)
        print("acaba en %d: %s" % (q, "EXACTO" if q == fin else "SOBRAN %d B" % (fin - q)))
    except Desalineado as ex:
        print("DESALINEADO: %s" % ex)


if __name__ == "__main__":
    sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
    main()
