# Sondas de diagnóstico para Unreal Engine 3

**Qué es esto:** el catálogo de las **44 sondas** (líneas de diagnóstico con etiqueta, `debugf(... "[ETIQUETA] ...")`)
que se pusieron en el motor de UE3 mientras se regeneraba el editor de **CrimeCraft** (UE3 build 576,
licensee 5) desde un SDK posterior (v867). Cada una contestó una pregunta concreta (una muerte sin causa,
un byte de desfase al serializar, una reserva de 3 GB) y casi todas se **retiraron del motor el
7/12/2026**: aquí quedan para **reutilizarlas en otro juego UE3** sin reinventarlas.

**Cómo usarlo:**
- Cada sección dice **dónde va** (el símbolo de UE3, no un número de línea), **qué pregunta responde**,
  **qué encontró**, **su código** y **si sirve fuera de CrimeCraft**.
- **Sólo está el código nuestro.** El de Epic que lo rodea NO se reproduce (licencia): donde hace falta
  situar la sonda se describe en prosa. Hace falta un SDK de UE3 propio para aplicarlas.
- Las referencias a `docs/…`, `TASKS.md` y «registro nº N» apuntan al espacio de trabajo del proyecto
  (privado); el resumen de lo que encontraron está aquí.

**Regla que dejaron:** una sonda **sólo observa**. Las que se quedaron en el motor (`se queda`) lo hacen porque
dejaron de ser sólo eso: una es una guarda de límites, otra avisa de una ruta de respaldo.

## Índice

| etiqueta | dónde va | ¿sirve para otro juego? | estado en el motor |
| --- | --- | --- | --- |
| `[OP]` | `UStruct::SerializeExpr` (cuerpo en `ScriptSerialization.h`, bloque | sí | quitada |
| `[PARSER]` | `UStruct::SerializeExpr` (`ScriptSerialization.h`), dentro de cada bucle | sí | se queda |
| `[SALTO]` | `UStruct::SerializeExpr` (`ScriptSerialization.h`), rama | sí | quitada |
| `[NEXT]` | `UField::Serialize`, alrededor de `Ar << Next`: se guarda `Ar.Tell()` antes | sí | quitada |
| `[TAG]` | `UStruct::SerializeTaggedProperties`, rama de carga, en el bucle de | sí | quitada |
| `[REC]` | en **todas** las llamadas recursivas de `UStruct::SerializeExpr` (~64), vía | sí | quitada |
| `[TOKENS]` | un **anillo** de los últimos N tokens | sí | quitada |
| `[SZ]` | `UStruct::Serialize`, en la carga del guion: justo después de leer | sí | se queda |
| `[BYTECODE]` | `UStruct::Serialize`, dos sitios: (1) en la rama de carga, antes del bucle | sí | quitada |
| `[GC-DESAJUSTE]` | `UStruct::Serialize`, al final de la carga: después del segundo recorrido | sí | quitada |
| `[EXPR]` | entrada de `UStruct::SerializeExpr` (`UnClass.cpp`), antes de incluir el | sí | quitada |
| `[MASCARA]` | `UState::Serialize`, justo después de `Super::Serialize( Ar )` (o sea, donde | sí | quitada |
| `[CFD]` | entrada de `UObject::ConditionalFinishDestroy`, antes de la guarda | sí | quitada |
| `[CFD-SET]` | `UObject::ConditionalFinishDestroy`, dentro de la guarda, después de | sí | quitada |
| `[CFD-OUT]` | `UObject::ConditionalFinishDestroy`, justo después de `FinishDestroy()` y | sí | quitada |
| `[BYTE]` | `UByteProperty::SerializeItem`, justo después de calcular | sí | quitada |
| `[ENUM]` | `UByteProperty::Serialize`, alrededor de `Ar << Enum` (después de | sí | quitada |
| `[STRUCT-NULO]` | `UStructProperty::Link`, después de `Super::Link` y justo antes de | sí | quitada |
| `[SPROP-NULO]` | `UStructProperty::Serialize`, alrededor de `Ar << Struct` (después de | sí | quitada |
| `[PILA]` | en `BinnedAllocFromOS` (Windows, `MallocBinnedWindows.h`), justo después de | sí | quitada |
| `[VQ]` | función `GDumpAddressSpace` (en `MallocBinnedWindows.h`), llamada desde | sí | se queda |
| `[PETICION]` | en `appMalloc` y `appRealloc` (`UnAnsi.cpp`), como primera sentencia, antes de | sí | quitada |
| `[PKG]` | en `ULinkerLoad::SerializePackageFileSummary`: una marca «abriendo» antes de | sí | quitada |
| `[PRELOAD-NULO]` | en `ULinkerLoad::Preload`, inmediatamente antes de `check(Object)`, sólo si | sí | quitada |
| `[COPIA-COCINADA]` | en `ULinkerLoad::CreateExport`, rama del editor para exportaciones forzadas | sí | se queda |
| `[CDO]` | en `ULinkerLoad::CreateExport`, en la rama `Template == NULL`, justo antes de | sí | quitada |
| `[SUPER-NULO]` | en `ULinkerLoad::CreateExport`, justo después de asignar | sí | quitada |
| `[IDX]` | en `ULinkerLoad::IndexToObject`, rama `Index > 0` con índice de exportación | sí | quitada |
| `[REF]` | en `ULinkerLoad::operator<<( UObject*& )`, después de copiar el objeto resuelto a | sí | quitada |
| `[NOMBRE]` | en `ULinkerLoad::operator<<( FName& )`, dentro del `if( !NameMap.IsValidIndex(...) )`, | sí | quitada |
| `[RHI]` | en `RHIInit` (`DynamicRHI.cpp`): una línea en cada rama de elección de API | sí | quitada |
| `[DRAW]` | `FViewport::Draw`, en la primera línea del cuerpo, antes de la guarda de | sí | quitada |
| `[PINCEL]` | `ULevel::GetBrush`, después del `Cast<ABrush>( Actors(1) )` y antes de los | sí | quitada |
| `[PINCEL-SUB]` | `AWorldInfo::LoadSecondaryLevels`, dentro del arreglo nuestro que crea el | sí | quitada |
| `[ADDTOWORLD]` | `UWorld::AddToWorld`, tras el paso que enruta `BeginPlay` a las secuencias y | sí | quitada |
| `[VFTAB]` | `ULocalPlayer::FinishDestroy`, primera línea, **fuera** del `if( !IsTemplate() )` | sí | quitada |
| `[FINPLAYER]` | `ULocalPlayer::FinishDestroy`, frase por frase: al entrar en la rama | sí | quitada |
| `[PROPS]` | `ULocalPlayer::FinishDestroy`, justo antes de `RemoveObserver()` | sí | quitada |
| `[TEXCOORD]` | `FSkeletalMeshVertexBuffer` en la serialización de `FStaticLODModel` | sí | quitada |
| `[PARIDAD]` | helper estático `GSondaParidad( Donde, Ar, Duenio )` llamado en | sí | quitada |
| `[BARRERA-IDLE]` | `WxEditorFrame::OnIdle` (el latido de 20 Hz que añadimos nosotros): el | con reservas | quitada |
| `[BARRERA]` | `UWindowsClient::ProcessDeferredMessages`: cada | igual que [B | quitada |
| `[APAGADO]` | `UEditorEngine::Send`, rama `CALLBACK_PreEngineShutdown`, justo antes de | poco por sí  | quitada |
| `[VIEWPORT]` | `UUnrealEdEngine::RedrawLevelEditingViewports`, al principio, antes de la | sí | quitada |

## El guion y su serialización (`Core`: UStruct, UProperty, bytecode)

### [OP]
- **Dónde va:** `UStruct::SerializeExpr` (cuerpo en `ScriptSerialization.h`, bloque
  `SERIALIZEEXPR_INC`), justo después de leer el byte del token (`XFER(BYTE)` y
  `Expr = Script(iCode-1)`), antes del despacho por tipo de token. Con un interruptor global
  `GTrazaOpsBytecode` definido en `UnClass.cpp` y declarado `extern` en la cabecera.
- **Qué pregunta responde:** qué token lee el parser en cada posición del guion, para
  alinearlo contra los bytes del fichero (`bcstart` de `[SZ]` + `pos`) con
  `tools/alinea-traza.py` y localizar la rama de token mal portada.
- **Qué encontró:** localizó las ramas de token que divergían entre la 576 y la 867
  (`docs/plan-brecha-tipos.md`, fila 5; `docs/crimecraft-u-serializacion.md` cerca de la
  línea 1090: la ranura de puntero de 8 bytes en `CCPawn`). Coste medido: ~200x más lenta
  la corrida con la traza entera (584 structs de 10.816 en 300 s); acotada a la cola seguía
  dando ~29.000 líneas. Por eso se sustituyó por el anillo `[TOKENS]`
  (`docs/tarea-relevo-576.md` §19; `docs/la-carga.md` §5).
- **Código:**
```cpp
// UnClass.cpp (definición) y ScriptSerialization.h (extern INT GTrazaOpsBytecode;)
INT GTrazaOpsBytecode = 0;

// en SerializeExpr, tras leer Expr:
if( GTrazaOpsBytecode && Ar.Ver() < 700 && iCode + 120 >= Script.Num() )
{
	debugf( NAME_Log, TEXT("[OP] %s pos=%i/%i Expr=0x%02X"), *GetFullName(), iCode-1, Script.Num(), (INT)Expr );
}
```
- **¿Sirve para otro juego UE3?:** sí. Es genérica para cualquier paquete cuyo bytecode no
  case con el SDK; cambiar el filtro `Ver() < 700` por la versión del paquete a estudiar.
  Ojo: `pos + bcstart` = offset en fichero sólo si el guion en memoria no se infla
  (ranura de puntero de 4 bytes, paquetes < 639).
- **Estado:** QUITADA (con su interruptor `GTrazaOpsBytecode` y el `extern`).

### [PARSER]
- **Dónde va:** `UStruct::SerializeExpr` (`ScriptSerialization.h`), dentro de cada bucle
  `while( SerializeExpr(...) != EX_EndFunctionParms )`: rama de nativas (`EX_FirstNative`),
  nativas extendidas (`EX_ExtendedNative`), `EX_FinalFunction`,
  `EX_VirtualFunction`/`EX_GlobalFunction` y las comparaciones de delegados. Se comprueba
  en cada vuelta, después de leer un parámetro.
- **Qué pregunta responde:** el bucle de Epic busca el terminador sin comprobar que queden
  bytes; si el parser se desvía, se come el guion y revienta con un assert de `Array.h` en
  la entrada de `SerializeExpr` que no dice ni dónde ni por qué. La guarda convierte eso en
  un error fatal que nombra objeto, `iCode`, `Script.Num()` y `Ar.Ver()`.
- **Qué encontró:** nombró `CCPVPBot:IsCoverExposedToAnEnemy` (iCode=1052 == Script.Num()),
  que llevó a las siete operaciones `EX_DynArray*` con un hijo de más
  (`docs/tarea-relevo-576.md` §19, «Y ESO SE ARREGLA»). Más tarde, con `Ar.Ver()=867` en
  `city10_CTZ_OnePoint`, destapó que los recorridos no persistentes usaban la versión del
  motor: registro nº 84 de `hipotesis-refutadas.md`; `docs/auditoria-2026-12-04.md`.
- **Código:**
```cpp
// cuerpo añadido al bucle de Epic que busca EX_EndFunctionParms
// (antes era un `while(...);` sin cuerpo):
{
	if( iCode >= Script.Num() || iCode < 0 )
	{
		appErrorf( TEXT("[PARSER] lista de parametros sin terminar en %s: iCode=%i  Script.Num()=%i  Ar.Ver()=%i  (falta EX_EndFunctionParms)"),
			*GetFullName(), iCode, Script.Num(), Ar.Ver() );
		break;
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, genérica. Es la primera guarda a poner cuando un
  paquete de otro linaje revienta en `SerializeExpr`.
- **Estado:** SE QUEDA (los 5 sitios). No es sólo un log: es una **guarda de límites** que
  cambia el final de un desvío (de assert/lectura fuera del array a error fatal con
  nombre), el propio documento la presenta como arreglo, y es la señal que el registro
  nº 84 usó para diagnosticar. Sí se quitó de dentro la llamada a `GVolcaTokens`
  (parte de `[TOKENS]`).

### [SALTO]
- **Dónde va:** `UStruct::SerializeExpr` (`ScriptSerialization.h`), rama
  `EX_JumpIfFilterEditorOnly`, después de leer el `WORD` del destino del salto y antes del
  `if` que asigna `iCode = JumpIdx`.
- **Qué pregunta responde:** es la única rama que **asigna** `iCode` desde el fichero; si el
  destino se saliera del guion, la siguiente llamada entraría con el índice fuera. Registra
  si la rama se toma y si el destino se sale.
- **Qué encontró:** salió **muda**: la rama no se ejecuta en esa carga y su destino nunca
  se sale. Hipótesis refutada (`docs/tarea-relevo-576.md` §19, tabla «Cuatro candidatos
  caídos»; commit `31aea051`).
- **Código:**
```cpp
{
	static INT GVecesSalto = 0;
	UBOOL const bSeToma = ( Ar.IsObjectReferenceCollector()
#if WITH_EDITORONLY_DATA
		&& Ar.IsFilterEditorOnly()
#endif
		);
	UBOOL const bSeSale = ( (INT)JumpIdx >= Script.Num() || (INT)JumpIdx < 0 );
	if( ( bSeToma || bSeSale ) && GVecesSalto < 20 )
	{
		GVecesSalto++;
		debugf( NAME_Warning,
			TEXT("[SALTO] %s pos=%i  JumpIdx=%i  Script.Num()=%i  se_toma=%i  SE_SALE=%i%s"),
			*GetFullName(), iCode-1-sizeof(WORD), (INT)JumpIdx, Script.Num(),
			(INT)bSeToma, (INT)bSeSale,
			bSeSale ? TEXT("   <<<<<< FUERA DEL GUION") : TEXT("") );
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, genérica (todo UE3 con `EX_JumpIfFilterEditorOnly`).
- **Estado:** QUITADA.

### [NEXT]
- **Dónde va:** `UField::Serialize`, alrededor de `Ar << Next`: se guarda `Ar.Tell()` antes
  y, después, se relee el entero crudo de disco (Seek atrás, Serialize 4 bytes, Seek
  adelante) para compararlo con el puntero resuelto.
- **Qué pregunta responde:** si el enlazador está perdiendo **todas** las referencias a
  objeto (sospecha: `Ar << Next` con `UField*` contra un `operator<<(UObject*&)` que MSVC
  acepta creando un temporal) o sólo las de `UByteProperty::Enum`.
- **Qué encontró:** `disco=35116 -> Next=0x55900B60`: las referencias **positivas**
  resuelven; el mecanismo del temporal queda descartado. Lo que fallaba eran sólo índices
  negativos concretos (`docs/tarea-relevo-576.md`, «la medida que lo zanjó», junto a
  `[ENUM]`).
- **Código:**
```cpp
INT const GTellNext = (INT)Ar.Tell();
// ... aquí va la lectura de Next de Epic ...
{
	static INT GVecesNext = 0;
	if( Ar.Ver() < 700 && GTellNext > 18755000 && GTellNext < 18759500 && GVecesNext < 40 )
	{
		INT Crudo = 0;
		if( Ar.IsLoading() )
		{
			Ar.Seek( GTellNext );
			Ar.Serialize( &Crudo, 4 );
			Ar.Seek( GTellNext + 4 );
		}
		GVecesNext++;
		debugf( NAME_Warning, TEXT("[NEXT] pos=%-10i disco=%-10i -> Next=0x%08X  %s"),
			GTellNext, Crudo, (INT)Next, *GetFullName() );
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, la técnica «disco frente a puntero» es genérica; la
  ventana de offsets es de `CrimeCraft.u` y hay que cambiarla. El índice de disco se lee a
  4 bytes: vale mientras `PACKAGE_INDEX` sea un `INT`.
- **Estado:** QUITADA.

### [TAG]
- **Dónde va:** `UStruct::SerializeTaggedProperties`, rama de carga, en el bucle de
  etiquetas: `Ar.Tell()` antes de `Ar << Tag`, log después; y un segundo log en la rama
  `Tag.Name == NAME_None` antes del `break`.
- **Qué pregunta responde:** dónde ve el motor cada etiqueta, para contrastarlo con el
  recorrido independiente de `tools/camina-tags.py` y encontrar dónde se desalinea el
  flujo de propiedades.
- **Qué encontró:** el tag 29 empezaba **un byte** después del 28 (`CoverHint`, tamaño 8):
  el motor consumió 1 byte donde el fichero tenía 8 — origen del `Bad name index`
  (`docs/tarea-relevo-576.md`, «el desvío, cazado al BYTE»). Trampa de lectura anotada en el
  mismo documento: la sonda imprimía `Size`/`ArrayIndex` también para el `None`, donde son
  basura; el par `size=<basura>` + `*** None` es el fin normal del flujo.
- **Código:**
```cpp
INT const GTellAntes = (INT)Ar.Tell();
// ... aquí va la lectura de la etiqueta de Epic ...
{
	static INT GVecesTag = 0;
	if( Ar.Ver() < 700 && GTellAntes > 18758000 && GTellAntes < 18760000 && GVecesTag < 40 )
	{
		GVecesTag++;
		debugf( NAME_Warning,
			TEXT("[TAG] %-3i pos=%-10i fin=%-10i  size=%-6i arrayidx=%-3i"),
			GVecesTag, GTellAntes, (INT)Ar.Tell(), Tag.Size, Tag.ArrayIndex );
	}
}
// dentro de la rama del None, antes del break:
if( Ar.Ver() < 700 && GTellAntes > 18758000 && GTellAntes < 18760000 )
{
	debugf( NAME_Warning, TEXT("[TAG] *** None en pos=%i -- fin del flujo"), GTellAntes );
}
```
- **¿Sirve para otro juego UE3?:** sí, genérica; cambiar la ventana. Mejora pendiente: en el
  caso `None`, no imprimir `Size`/`ArrayIndex`.
- **Estado:** QUITADA.

### [REC]
- **Dónde va:** en **todas** las llamadas recursivas de `UStruct::SerializeExpr` (~64), vía
  una macro `SERIALIZA_HIJO()` que sustituye a `SerializeExpr( iCode, Ar )` en
  `ScriptSerialization.h` (incluida la de `HANDLE_OPTIONAL_DEBUG_INFO`), y un ayudante
  `GCompruebaHijo` en `UnClass.cpp`. Se evalúa **antes** de cada llamada hija.
- **Qué pregunta responde:** qué sitio llama a `SerializeExpr` con `iCode` ya fuera del
  guion. `__LINE__` dentro de la macro da la línea de la expansión, así que **una sola
  definición nombra a los 64 llamantes** sin tocarlos uno a uno. Es una expresión (operador
  coma) para valer dentro de los `while(...)`.
- **Qué encontró:** `linea=459` = el bucle de parámetros de `EX_FinalFunction`; víctima, no
  causa: el parser ya venía desviado (`docs/tarea-relevo-576.md` §19, «LA SONDA EN LAS
  LLAMADAS RECURSIVAS NOMBRÓ AL CULPABLE»; commit `2df51d8e`). Tras poner `[PARSER]`, ya no
  dispara.
- **Código:**
```cpp
// ScriptSerialization.h
extern void GCompruebaHijo( INT iCode, INT Total, INT Version, INT Linea, const TCHAR* Quien );

#define SERIALIZA_HIJO() \
	( GCompruebaHijo( iCode, Script.Num(), Ar.Ver(), __LINE__, *GetFullName() ), SerializeExpr( iCode, Ar ) )

// UnClass.cpp
void GCompruebaHijo( INT iCode, INT Total, INT Version, INT Linea, const TCHAR* Quien )
{
	if( ( iCode < 0 || iCode >= Total ) && Version < 700 )
	{
		static INT GVecesHijo = 0;
		if( GVecesHijo < 12 )
		{
			GVecesHijo++;
			debugf( NAME_Warning,
				TEXT("[REC] *** LLAMADA FUERA *** linea=%-5i %s  iCode=%i  Script.Num()=%i  Ar.Ver()=%i"),
				Linea, Quien, iCode, Total, Version );
		}
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, y es de las más reutilizables: la técnica
  «macro + `__LINE__`» sirve para cualquier función recursiva con muchos sitios de
  llamada. Para aplicarla: sustituir con `re.subn` las llamadas y comprobar el recuento.
  Ojo: `ScriptSerialization.h` también se incluye desde `UContentCommandlets.cpp`
  (`UByteCodeSerializer`), donde la macro tiene que compilar igual.
- **Estado:** QUITADA (macro, `extern`, ayudante; las ~59 llamadas vuelven a
  `SerializeExpr( iCode, Ar )`, como en Epic).

### [TOKENS]
- **Dónde va:** un **anillo** de los últimos N tokens. Registro: en
  `UStruct::SerializeExpr` (`ScriptSerialization.h`), justo después de leer cada token
  (`GRegistraToken`). Volcado (`GVolcaTokens`): sólo cuando algo se sale — desde `[EXPR]`
  y desde la guarda `[PARSER]`, antes del `appErrorf`.
- **Qué pregunta responde:** por qué el parser entró en una rama (p. ej. leyó un byte
  `>= EX_FirstNative` que no era una nativa) — ver los tokens anteriores al fallo sin pagar
  el coste de `[OP]`: registrar son dos enteros; volcar, una vez.
- **Qué encontró:** con 64 entradas no llegaba al token culpable; con 512 el anillo estaba
  lleno y su entrada más vieja (`pos=90`) ya difería del fichero ⇒ el desvío era anterior;
  con 4096 cubre el guion entero. Mostró la cola **sana** y descartó el bucle de nativas
  como causa (`docs/tarea-relevo-576.md` §19, tabla de candidatos). La causa resultó ser el
  hijo de más en `EX_DynArrayFindStruct` y compañía.
- **Código:**
```cpp
// UnClass.cpp
#define NTOKENS_ANILLO 4096
INT GTokenPos[NTOKENS_ANILLO];
INT GTokenVal[NTOKENS_ANILLO];
INT GTokenIdx = 0;

void GRegistraToken( INT Pos, INT Valor )
{
	GTokenPos[GTokenIdx] = Pos;
	GTokenVal[GTokenIdx] = Valor;
	GTokenIdx = ( GTokenIdx + 1 ) % NTOKENS_ANILLO;
}

void GVolcaTokens( const TCHAR* Quien, INT iCode, INT Total, INT Version )
{
	debugf( NAME_Warning, TEXT("[TOKENS] *** volcado en %s ***  iCode=%i  Script.Num()=%i  Ar.Ver()=%i"),
		Quien, iCode, Total, Version );
	debugf( NAME_Warning, TEXT("[TOKENS] ultimos %i tokens, del mas viejo al mas nuevo:"), NTOKENS_ANILLO );
	for( INT i = 0; i < NTOKENS_ANILLO; i++ )
	{
		INT const k = ( GTokenIdx + i ) % NTOKENS_ANILLO;
		debugf( NAME_Warning, TEXT("[TOKENS]   pos=%-6i Expr=0x%02X%s"),
			GTokenPos[k], GTokenVal[k],
			( GTokenVal[k] >= 0x70 ) ? TEXT("   <-- >= EX_FirstNative (0x70)") : TEXT("") );
	}
}

// ScriptSerialization.h, tras leer Expr:
{
	extern void GRegistraToken( INT Pos, INT Valor );
	GRegistraToken( iCode-1, (INT)Expr );
}

// ScriptSerialization.h, dentro de la guarda [PARSER], antes del appErrorf:
extern void GVolcaTokens( const TCHAR*, INT, INT, INT );
GVolcaTokens( *GetFullName(), iCode, Script.Num(), Ar.Ver() );
```
- **¿Sirve para otro juego UE3?:** sí, genérica. Es el patrón «anillo + volcado al fallar»
  (el mismo de `[PETICION]` para las lecturas): coste casi cero mientras todo va bien.
  Dimensionar N para cubrir el guion más largo sospechoso.
- **Estado:** QUITADA (anillo, registro y los 5 volcados dentro de `[PARSER]`).

### [SZ]
- **Dónde va:** `UStruct::Serialize`, en la carga del guion: justo después de leer
  `ScriptBytecodeSize` y `ScriptStorageSize` (y del arreglo `GVersionBytecode`), antes de
  leer los bytes del guion. `Ar.Tell()` en ese punto es `bcstart`.
- **Qué pregunta responde:** dónde empieza el guion de cada struct **dentro del fichero**,
  y cuánto mide; la mitad que falta para alinear `[OP]` contra los bytes (`bcstart + pos`).
- **Qué encontró:** usada como instrumento estable, no como experimento:
  `docs/guia-paquetes-a-mano.md` (receta para localizar el guion de una función),
  `docs/guia-reponer-clases.md`. Es también la señal de fase con la que se mide T40:
  registro nº 94 («la fase de `[SZ]` tarda 251 s»). `docs/auditoria-2026-12-05.md`: no se
  puede apagar sin recompilar; `docs/auditoria-2026-12-05-noche.md`: ~20.000 líneas por log
  en `city07_FFA`.
- **Código:**
```cpp
if (Ar.Ver() < 700)
{
	debugf( NAME_Log,
		TEXT("[SZ] %s ver=%i bytecode=%i storage=%i bcstart=%i"),
		*GetFullName(), Ar.Ver(), ScriptBytecodeSize, ScriptStorageSize,
		(INT)Ar.Tell() );
}
```
- **¿Sirve para otro juego UE3?:** sí, genérica (cambiar el filtro de versión).
  `ScriptStorageSize` sólo existe desde la 639 (`VER_USTRUCT_SERIALIZE_ONDISK_SCRIPTSIZE`).
- **Estado:** SE QUEDA. `TASKS.md` §5 dice explícitamente «Se quitan tras T40, que usa
  `[SZ]`», y T40 está **reabierta** el 7/12. Se quitó primero y se restauró tal cual.

### [BYTECODE]
- **Dónde va:** `UStruct::Serialize`, dos sitios: (1) en la rama de carga, antes del bucle
  principal `while( iCode < ScriptBytecodeSize )`, comparando `ScriptBytecodeSize` con
  `Script.Num()`; (2) dentro del `if( iCode != ScriptBytecodeSize )` posterior, justo antes
  del `appErrorf("Script serialization mismatch")` de Epic.
- **Qué pregunta responde:** si el bucle principal es el que llama a `SerializeExpr` con
  `iCode == Script.Num()` (sólo posible si el tope supera al array).
- **Qué encontró:** **mudas las dos** ⇒ `ScriptBytecodeSize == Script.Num()` y el bucle
  principal no es el culpable (`docs/tarea-relevo-576.md` §19, «la segunda sonda descarta el
  bucle que parecía obvio»).
- **Código:**
```cpp
// (1) antes del bucle principal
if( Ar.IsLoading() && Ar.Ver() < 700 && ScriptBytecodeSize != Script.Num() )
{
	debugf( NAME_Warning,
		TEXT("[BYTECODE] *** TOPE Y ARRAY NO COINCIDEN *** %s: ScriptBytecodeSize=%i  Script.Num()=%i"),
		*GetFullName(), ScriptBytecodeSize, Script.Num() );
}

// (2) dentro del if de desajuste, antes del appErrorf de Epic
debugf( NAME_Warning,
	TEXT("[BYTECODE] recorrido desajustado en %s: iCode=%i  ScriptBytecodeSize=%i  Script.Num()=%i"),
	*GetFullName(), iCode, ScriptBytecodeSize, Script.Num() );
```
- **¿Sirve para otro juego UE3?:** sí, genérica.
- **Estado:** QUITADA (los dos sitios; el `appErrorf` de Epic se queda).

### [GC-DESAJUSTE]
- **Dónde va:** `UStruct::Serialize`, al final de la carga: después del segundo recorrido
  del guion con `FArchiveObjectReferenceCollector` (el que llena `ScriptObjectReferences`),
  comparando dónde terminó (`iCode2`) con `Script.Num()`.
- **Qué pregunta responde:** si el troceado de tokens es coherente: un recorrido que no
  termina exactamente en `Script.Num()` delata una rama mal portada. Muda si todo va bien.
- **Qué encontró:** 0 desajustes de 118 structs tras las correcciones de ranura y
  `EX_Context` (`docs/crimecraft-u-serializacion.md`, cerca de «Sonda permanente»;
  `docs/plan-brecha-tipos.md`: «`[GC-DESAJUSTE]` 0 de 118»).
- **Código:**
```cpp
// después del while( iCode2 < Script.Num() ) { SerializeExpr( iCode2, ObjectReferenceCollector ); }
if (Ar.Ver() < 700 && iCode2 != Script.Num())
{
	debugf( NAME_Warning,
		TEXT("[GC-DESAJUSTE] %s: iCode2=%i / Script.Num()=%i  (tokens mal leidos)"),
		*GetFullName(), iCode2, Script.Num() );
}
```
- **¿Sirve para otro juego UE3?:** sí, genérica y barata; buena candidata a dejar puesta
  durante un port de paquetes de otro linaje.
- **Estado:** QUITADA. (Nota: `docs/la-carga.md` §5 y
  `docs/crimecraft-u-serializacion.md` la describen como «sonda permanente»; esos documentos
  quedan por detrás del fuente.)

### [EXPR]
- **Dónde va:** entrada de `UStruct::SerializeExpr` (`UnClass.cpp`), antes de incluir el
  cuerpo de `ScriptSerialization.h`: si `iCode` ya está fuera del guion al entrar.
  Requería `#include <intrin.h>` para `_ReturnAddress()`.
- **Qué pregunta responde:** con qué `iCode`, qué `Ar.Ver()` y qué token anterior se entra
  fuera de rango, y **quién llama** (dirección de retorno, exacta aunque la cadena de EBP
  esté rota; se resuelve con `tools/resuelve-direccion.py` contra el `.map`). Además dispara
  el volcado del anillo `[TOKENS]`.
- **Qué encontró:** `iCode=1052 == Script.Num()`, `Ar.Ver()=576` (descarta la familia
  «ranura de 8 bytes»), token anterior `0x53` (`EX_EndOfScript`), y llamante =
  `UStruct::SerializeExpr` ⇒ la llamada es recursiva (`docs/tarea-relevo-576.md` §19,
  «Lo que dijo la primera sonda `[EXPR]`» y «la tercera nombra al llamante»).
- **Código:**
```cpp
#include <intrin.h>   // para _ReturnAddress()

// primera cosa en SerializeExpr:
if( ( iCode < 0 || iCode >= Script.Num() ) && Ar.Ver() < 700 )
{
	static INT GVecesExpr = 0;
	if( GVecesExpr < 12 )
	{
		GVecesExpr++;
		debugf( NAME_Warning,
			TEXT("[EXPR] *** SE SALE *** %s  iCode=%i  Script.Num()=%i  Ar.Ver()=%i  (token anterior=0x%02X)  llamante=0x%08X"),
			*GetFullName(), iCode, Script.Num(), Ar.Ver(),
			( iCode > 0 && iCode <= Script.Num() ) ? (INT)Script(iCode-1) : -1,
			(UINT)_ReturnAddress() );
		GVolcaTokens( *GetFullName(), iCode, Script.Num(), Ar.Ver() );
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, genérica. `_ReturnAddress()` es de MSVC; el cast a
  `UINT` presupone 32 bits (en x64, imprimir con `%p`).
- **Estado:** QUITADA (con el `#include <intrin.h>`, que sólo usaba ella).

### [MASCARA]
- **Dónde va:** `UState::Serialize`, justo después de `Super::Serialize( Ar )` (o sea, donde
  termina `UStruct::Serialize`) y antes de leer las máscaras de sondeo/ignorado.
- **Qué pregunta responde:** cuánto consume `UStruct::Serialize` antes de la parte de
  estado, para decidir por medición si las máscaras ocupan 8+8 o 4+8 bytes en la 576.
- **Qué encontró:** `fin_UStruct=18965244` en `CCInstancePawn:DeadStateBase` ⇒ 46 bytes ⇒
  máscaras de **16 = 8+8**; encaja al byte con el «Got 116, Expected 192» del baseline.
  Dio lugar al «ARREGLO 1» de `UState::Serialize`, que se queda
  (`docs/tarea-relevo-576.md`, al principio, «Lo que sí lo decide es una medición»).
- **Código:**
```cpp
{
	static INT GVecesMascara = 0;
	FString const NombreMascara = GetFullName();
	UBOOL const bEsObjetivo = NombreMascara.InStr(TEXT("DeadStateBase")) >= 0;
	if( bEsObjetivo || GVecesMascara < 24 )
	{
		GVecesMascara++;
		debugf( TEXT("[MASCARA]%s %-52s fin_UStruct=%i"),
			bEsObjetivo ? TEXT(" *") : TEXT("  "), *NombreMascara, (INT)Ar.Tell() );
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, como técnica (medir el fin de la clase base para
  decidir el tamaño de los campos de la derivada). El nombre objetivo es de CrimeCraft; el
  tamaño de las máscaras depende de la versión (`VER_REDUCED_PROBEMASK_REMOVED_IGNOREMASK`).
- **Estado:** QUITADA (el arreglo de las máscaras se queda).

### [CFD]
- **Dónde va:** entrada de `UObject::ConditionalFinishDestroy`, antes de la guarda
  `Index != INDEX_NONE && !HasAnyFlags(RF_FinishDestroyed)`. Filtra por **nombre** de clase
  (`LocalPlayer`, `EditorPlayer`) porque `Core` no puede nombrar `ULocalPlayer`.
- **Qué pregunta responde:** en la segunda entrada sobre el mismo `this` al apagar,
  ¿`RF_FinishDestroyed` está puesto? Sí ⇒ la guarda de Core está rota; no ⇒ alguien borra
  la bandera o llama fuera de la guarda.
- **Qué encontró:** la guarda funciona; la bandera se pierde entre las dos llamadas sobre
  un objeto con el mismo `Index` (no es memoria reciclada), y cambia también el dword alto
  de las banderas (`docs/tarea-relevo-576.md` §33.2–§33.3). Relacionado: registro nº 99.
- **Código:**
```cpp
if( GetClass() != NULL )
{
	const FString NombreClase = GetClass()->GetName();
	if( NombreClase == TEXT("LocalPlayer") || NombreClase == TEXT("EditorPlayer") )
	{
		const QWORD Banderas = (QWORD)GetFlags();
		debugf( NAME_Warning,
			TEXT("[CFD] this=%08X clase=%s Index=%i flags=%08X%08X FinDestroyed=%i BeginDestroyed=%i NoAlcanzable=%i"),
			(DWORD)(SIZE_T)this, *NombreClase, Index,
			(DWORD)( Banderas >> 32 ), (DWORD)( Banderas & 0xFFFFFFFF ),
			HasAnyFlags(RF_FinishDestroyed) ? 1 : 0,
			HasAnyFlags(RF_BeginDestroyed) ? 1 : 0,
			HasAnyFlags(RF_Unreachable) ? 1 : 0 );
		GLog->Flush();
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, genérica (las banderas `RF_*` son de UE3); cambiar
  los nombres de clase. `GLog->Flush()` es importante: la sonda se pone para una caída.
- **Estado:** QUITADA.

### [CFD-SET]
- **Dónde va:** `UObject::ConditionalFinishDestroy`, dentro de la guarda, después de
  `SetFlags(RF_FinishDestroyed)` / `ClearFlags(RF_DebugFinishDestroyed)` y antes de
  `FinishDestroy()`.
- **Qué pregunta responde:** confirmar que la bandera queda puesta (la de entrada la lee
  antes de ponerla, así que su `FinDestroyed=0` no dice nada).
- **Qué encontró:** `FinDestroyed=1` en las dos vueltas (`C2`→`C3` en el dword bajo)
  (`docs/tarea-relevo-576.md` §33.2).
- **Código:**
```cpp
if( GetClass() != NULL )
{
	const FString NC = GetClass()->GetName();
	if( NC == TEXT("LocalPlayer") || NC == TEXT("EditorPlayer") )
	{
		debugf( NAME_Warning, TEXT("[CFD-SET] this=%08X clase=%s flags=%08X%08X FinDestroyed=%i"),
			(DWORD)(SIZE_T)this, *NC, (DWORD)(((QWORD)GetFlags())>>32),
			(DWORD)(((QWORD)GetFlags())&0xFFFFFFFF), HasAnyFlags(RF_FinishDestroyed)?1:0 );
		GLog->Flush();
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, como `[CFD]`.
- **Estado:** QUITADA.

### [CFD-OUT]
- **Dónde va:** `UObject::ConditionalFinishDestroy`, justo después de `FinishDestroy()` y
  antes de la comprobación `RF_DebugFinishDestroyed` («failed to route FinishDestroy»).
- **Qué pregunta responde:** si `RF_FinishDestroyed` sobrevive a la salida de la primera
  `FinishDestroy`.
- **Qué encontró:** sí sobrevive (`flags=…C220 FinDestroyed=1`); por tanto se pierde
  **después**, entre la primera y la segunda llamada (`docs/tarea-relevo-576.md` §33.2 y el
  resumen «Lo que ya está medido y no hay que repetir»).
- **Código:**
```cpp
if( GetClass() != NULL )
{
	const FString NC = GetClass()->GetName();
	if( NC == TEXT("LocalPlayer") || NC == TEXT("EditorPlayer") )
	{
		debugf( NAME_Warning, TEXT("[CFD-OUT] this=%08X clase=%s flags=%08X%08X FinDestroyed=%i Index=%i"),
			(DWORD)(SIZE_T)this, *NC, (DWORD)(((QWORD)GetFlags())>>32),
			(DWORD)(((QWORD)GetFlags())&0xFFFFFFFF), HasAnyFlags(RF_FinishDestroyed)?1:0, Index );
		GLog->Flush();
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, como `[CFD]`.
- **Estado:** QUITADA.

### [BYTE]
- **Dónde va:** `UByteProperty::SerializeItem`, justo después de calcular
  `bUseBinarySerialization` y antes de decidir entre lectura binaria (1 byte) o por nombre
  de enum.
- **Qué pregunta responde:** por qué el motor avanzó 1 byte donde la etiqueta decía 8:
  ¿`Enum` es NULL, está forzado el modo binario, cuánto dice el tag (`MaxReadBytes`)?
- **Qué encontró:** `Enum=0x00000000  MaxReadBytes=8  binario=1` en
  `CCBotPawnDebugInfo.CoverHint` ⇒ `Enum` NULL fuerza la rama binaria. Tras el arreglo:
  `binario=0` (`docs/tarea-relevo-576.md`, «Sonda puesta (`[BYTE]`…)» y «CONFIRMADO — la
  misma lectura, al bit»).
- **Código:**
```cpp
{
	static INT GVecesByte = 0;
	if( Ar.Ver() < 700 && Ar.Tell() > 18758000 && Ar.Tell() < 18760000 && GVecesByte < 20 )
	{
		GVecesByte++;
		debugf( NAME_Warning,
			TEXT("[BYTE] pos=%-10i Enum=0x%08X  MaxReadBytes=%-4i  binario=%i  tipo=%s  %s"),
			(INT)Ar.Tell(), (INT)Enum, MaxReadBytes, (INT)bUseBinarySerialization,
			*GetClass()->GetName(), *GetFullName() );
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, genérica; la ventana de offsets es de `CrimeCraft.u`.
- **Estado:** QUITADA.

### [ENUM]
- **Dónde va:** `UByteProperty::Serialize`, alrededor de `Ar << Enum` (después de
  `Super::Serialize`): `Ar.Tell()` antes, relectura cruda del índice de disco después.
- **Qué pregunta responde:** qué índice hay en disco y qué queda en el puntero `Enum`; si
  disco=-695 y Enum=0, se pierde una importación.
- **Qué encontró:** las referencias positivas resuelven; la negativa `-695` daba NULL. El
  mecanismo general de `Ar <<` funciona, el fallo era de esa importación concreta; tras el
  arreglo, `disco=-695 -> Enum=0x2BFBA3C0` (`docs/tarea-relevo-576.md`, «la medida que lo
  zanjó» y «CONFIRMADO»).
- **Código:**
```cpp
INT const GTellEnum = (INT)Ar.Tell();
// ... aquí va la lectura de Enum de Epic ...
{
	static INT GVecesEnum = 0;
	if( Ar.Ver() < 700 && GTellEnum > 18755000 && GTellEnum < 18759500 && GVecesEnum < 40 )
	{
		INT Crudo = 0;
		if( Ar.IsLoading() )
		{
			Ar.Seek( GTellEnum );
			Ar.Serialize( &Crudo, 4 );
			Ar.Seek( GTellEnum + 4 );
		}
		GVecesEnum++;
		debugf( NAME_Warning, TEXT("[ENUM] pos=%-10i disco=%-10i -> Enum=0x%08X  %s"),
			GTellEnum, Crudo, (INT)Enum, *GetFullName() );
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, como `[NEXT]` (misma técnica disco/puntero).
- **Estado:** QUITADA.

### [STRUCT-NULO]
- **Dónde va:** `UStructProperty::Link`, después de `Super::Link` y justo antes de
  `Ar.Preload(Struct)` (que con NULL revienta, y la línea siguiente desreferencia
  `Struct->PropertiesSize`).
- **Qué pregunta responde:** **qué** propiedad llega con `Struct` NULL, antes de dejar que el
  assert salte.
- **Qué encontró:** `StructProperty CrimeCraft.CCPawn:TakeDamage.AddInfo`: su struct
  (`Engine.Actor.AdditionalHitInfo`, import 1711) existe en el `Engine.u` 576 del juego y no
  en el 867 del SDK; 167 imports de `CrimeCraft.u` no existen en lo construido
  (`docs/crimecraft-u-serializacion.md`; `docs/los-paquetes.md`; `docs/tarea-10-ramas.md`).
  Tras traer los structs, a 0 (`docs/plan-brecha-tipos.md`, fila 1).
- **Código:**
```cpp
if (Struct == NULL)
{
	debugf( NAME_Log,
		TEXT("[STRUCT-NULO] UStructProperty::Link con Struct=NULL en '%s' (fuera de '%s')"),
		*GetFullName(), GetOuter() ? *GetOuter()->GetFullName() : TEXT("(sin outer)") );
}
```
- **¿Sirve para otro juego UE3?:** sí, genérica y muy útil cuando se cargan paquetes contra
  un `Engine.u`/`Core.u` distinto del original (imports que no existen).
- **Estado:** QUITADA. (`docs/la-carga.md` §5 y `docs/los-paquetes.md` la siguen citando como
  instrumento vigente.)

### [SPROP-NULO]
- **Dónde va:** `UStructProperty::Serialize`, alrededor de `Ar << Struct` (después de
  `Super::Serialize`): `Ar.Tell()` antes, log después si quedó NULL.
- **Qué pregunta responde:** si el `Serialize` corrió y leyó un índice que no resolvió, o si
  ni siquiera corrió; la posición distingue las dos cosas (para luego leer los 4 bytes del
  índice en el fichero).
- **Qué encontró:** sí corrió y leyó en `pos=18828977` el índice −1712 ⇒ import 1711
  (`docs/tarea-10-ramas.md`, tabla «Cadena completa, cada eslabón medido»). A 0 tras el
  arreglo (`docs/plan-brecha-tipos.md`; `docs/plan-build-y-mapas.md`).
- **Código:**
```cpp
INT const PosStruct = Ar.Tell();
// ... aquí va la lectura de Struct de Epic ...
if ( Ar.Ver() < 700 && Struct == NULL )
{
	debugf( NAME_Log, TEXT("[SPROP-NULO] '%s' leyo Struct=NULL (el indice estaba en pos=%i)"),
		*GetFullName(), PosStruct );
}
```
- **¿Sirve para otro juego UE3?:** sí, genérica (cambiar el filtro de versión). Pareja natural
  de `[STRUCT-NULO]`.
- **Estado:** QUITADA.

## El linker, la memoria y el arranque (`ULinkerLoad`, asignador, RHI)

### [PILA]
- **Dónde va:** en `BinnedAllocFromOS` (Windows, `MallocBinnedWindows.h`), justo después de
  `VirtualAlloc`: una llamada con `bForzar=TRUE` cuando devuelve NULL, y otra con `bForzar=FALSE`
  para las reservas grandes que sí funcionan (contexto).
- **Qué pregunta responde:** quién pide una reserva gigantesca (≈2,85 GB) que hace fallar
  `VirtualAlloc` — captura la dirección de retorno en el momento de la petición.
- **Qué encontró:** el marco 0 (`llamante_inmediato`) fue fiable y, resuelto contra el `.map`,
  llevó a `operator<<(FArchive&, TArray<short>&)` (docs/tarea-relevo-576.md §12). Los marcos 1..N
  NO son fiables: siguen una cadena de EBP muerta y dieron `SerializePackageFileSummary`, que las
  marcas `[PKG]` refutaron (hipotesis-refutadas.md, registro 5; docs/crimecraft-u-serializacion.md
  §9–11). Lección: para el llamante real, `_ReturnAddress()` (ver `[PETICION]`).
- **Código:**
```cpp
extern "C" __declspec(dllimport) unsigned short __stdcall RtlCaptureStackBackTrace(
	unsigned long FramesToSkip, unsigned long FramesToCapture, void** BackTrace, unsigned long* BackTraceHash );

const UINT UMBRAL_PILA = 1024 * 1024;	// 1 MB: por debajo, ruido
const INT  MAX_PILAS    = 60;			// tope de capturas

inline void GCaptureAllocStack( UINT Size, UBOOL bForzar )
{
	static INT Capturadas = 0;
	if( !bForzar && ( Size < UMBRAL_PILA || Capturadas >= MAX_PILAS ) )
		return;
	Capturadas++;
	FILE* F = fopen( "binned.log", "a" );
	if( !F ) return;
	void* Marcos[ 24 ];
	for( INT i = 0; i < 24; i++ ) Marcos[ i ] = NULL;
	unsigned short N = RtlCaptureStackBackTrace( 1, 24, Marcos, NULL );
	// SOLO el marco 0 es fiable: los siguientes salen de una cadena de EBP muerta.
	fprintf( F, "[PILA] size=%u bytes (%u KB)  base_modulo=0x%08X  marcos=%u(no fiable)  llamante_inmediato=0x%08X\n",
		Size, Size / 1024, (UINT)GetModuleHandle(NULL), (unsigned)N, N > 0 ? (UINT)Marcos[ 0 ] : 0u );
	fflush( F ); fclose( F );
}

// en BinnedAllocFromOS, tras VirtualAlloc:
//   if( Ptr == NULL ) GCaptureAllocStack( Size, TRUE ); else GCaptureAllocStack( Size, FALSE );
```
- **¿Sirve para otro juego UE3?:** sí, para cualquier `OutOfMemory` de Windows/x86 en el binned
  allocator. Pero sólo el marco 0; para el llamante verdadero es mejor `[PETICION]`. Las
  direcciones se traducen con el `.map` del mismo enlazado (base del módulo por ASLR).
- **Estado:** QUITADA (función, declaración de `RtlCaptureStackBackTrace`, constantes, comentario y
  las dos llamadas en `BinnedAllocFromOS`).

### [VQ]
- **Dónde va:** función `GDumpAddressSpace` (en `MallocBinnedWindows.h`), llamada desde
  `BinnedAllocFromOS` cuando `VirtualAlloc` devuelve NULL (modo 1, con las 24 regiones mayores) y
  como muestreo cada 128 reservas (modo 0); y desde `FMallocBinned::OutOfMemory`
  (`MallocBinned.h`) justo ANTES de `appErrorf`, porque el diálogo modal corta la escritura.
- **Qué pregunta responde:** ¿el `OutOfMemory` es agotamiento, fragmentación (hueco contiguo
  insuficiente), proyección de ficheros (MEM_MAPPED) o una petición absurda? Recorre el espacio de
  direcciones con `VirtualQuery` y resume libre/reservado/comprometido, el desglose por tipo
  (privado / mapeado / imagen) y el mayor hueco libre.
- **Qué encontró:** que NO era memoria: `libreMB=2699`, hueco mayor de 2 GB, y una sola petición de
  ~2,85 GB → contador corrupto (docs/espacio-direcciones.md «El resultado, medido»;
  docs/tarea-relevo-576.md §12; docs/plan-reparacion.md). Se repitió más tarde con
  `libreMB=2767` frente a una petición de ~4 GB (`0xFFFFFFEC` leído sin signo)
  (docs/plan-brecha-tipos.md: «Y NO era falta de memoria — lo dice la sonda `[VQ]`»).
- **Código:** (lo esencial; el original lleva además nombres legibles de estado/tipo y una lista
  ordenada de las 24 regiones no libres mayores)
```cpp
inline void GDumpAddressSpace( const char* Motivo, UINT SizePedido, int Modo )
{
	FILE* F = fopen( "binned.log", "a" );
	if( !F ) return;
	unsigned __int64 KBTotal = 0, KBFree = 0, KBReserve = 0, KBCommit = 0;
	unsigned __int64 KBPriv = 0, KBMapped = 0, KBImage = 0, KBOtro = 0, KBHuecoMayor = 0;
	UINT_PTR DirHuecoMayor = 0; INT Regiones = 0;
	MEMORY_BASIC_INFORMATION MBI; UINT_PTR Dir = 0;
	while( VirtualQuery( (LPCVOID)Dir, &MBI, sizeof(MBI) ) == sizeof(MBI) )
	{
		UINT_PTR Tam = (UINT_PTR)MBI.RegionSize, KB = Tam / 1024;
		KBTotal += KB; Regiones++;
		if( MBI.State == MEM_FREE ) { KBFree += KB; if( KB > KBHuecoMayor ) { KBHuecoMayor = KB; DirHuecoMayor = Dir; } }
		else if( MBI.State == MEM_RESERVE ) KBReserve += KB;
		else
		{
			KBCommit += KB;
			if( MBI.Type == MEM_PRIVATE ) KBPriv += KB;
			else if( MBI.Type == MEM_MAPPED ) KBMapped += KB;
			else if( MBI.Type == MEM_IMAGE ) KBImage += KB;
			else KBOtro += KB;
		}
		// (modo 1: se insertan en un top-24 las regiones no libres mayores)
		UINT_PTR Siguiente = Dir + Tam;
		if( Siguiente <= Dir ) break;
		Dir = Siguiente;
	}
	fprintf( F, "\n[VQ] ==== %s  (size_pedido=%u KB) ====\n", Motivo, SizePedido / 1024 );
	fprintf( F, "[VQ] regiones=%d  totalMB=%I64u  libreMB=%I64u  reservaMB=%I64u  compromMB=%I64u\n",
		Regiones, KBTotal / 1024, KBFree / 1024, KBReserve / 1024, KBCommit / 1024 );
	fprintf( F, "[VQ] comprometido -> privadoMB=%I64u  MAPEADOMB=%I64u  imagenMB=%I64u  otroMB=%I64u\n",
		KBPriv / 1024, KBMapped / 1024, KBImage / 1024, KBOtro / 1024 );
	fprintf( F, "[VQ] hueco libre mayor=%I64u KB en 0x%08X\n", KBHuecoMayor, (UINT)DirHuecoMayor );
	// modo 1: "[VQ]   0x%08X  %8I64u KB  <estado> <tipo>" por cada región del top
	fflush( F ); fclose( F );
}
```
- **¿Sirve para otro juego UE3?:** sí, mucho: es la primera pregunta ante cualquier
  `OutOfMemory` en un proceso de 32 bits, y no depende de nada del juego. Responde en una
  corrida «¿es memoria de verdad o es un tamaño basura?».
- **Estado:** SE QUEDA. `GDumpAddressSpace` también se llama desde `FMallocBinned::OutOfMemory`
  en `Core/Inc/MallocBinned.h`, que no está en este lote: quitar la definición rompería la
  compilación. Hay que quitarla a la vez que esa llamada (y entonces también las dos llamadas de
  `BinnedAllocFromOS`, el `static ContadorVolcados` si queda sin uso, `FVQRegion`,
  `VQNombreEstado`/`VQNombreTipo` y el bloque de comentario «VOLCADO DEL ESPACIO DE
  DIRECCIONES»). Queda también, sin etiqueta y fuera de este lote, la línea `alloc/FALLO` de
  `BinnedAllocFromOS` y los contadores `GBinned*` (definidos en `Launch/Src/Stubs.cpp`).

### [PETICION]
- **Dónde va:** en `appMalloc` y `appRealloc` (`UnAnsi.cpp`), como primera sentencia, antes de
  delegar en `GMalloc`.
- **Qué pregunta responde:** quién pide una reserva ≥ 1 MB, con el llamante EXACTO vía
  `_ReturnAddress()` (dato del compilador, no recorrido de pila). Si el tamaño pasa de 1 GB
  (contador corrupto), vuelca además el objeto en precarga, las últimas 6 precargas (Preload es
  recursivo) y el anillo de las últimas 60000 lecturas del linker (posición, 4 primeros bytes,
  longitud), para clavar al byte qué lectura trajo el número.
- **Qué encontró:** `appRealloc size=3055535642 llamante=0x0060C6CB`, que con `[VQ]` cerró la
  cadena «contador leído un byte fuera → `Empty(1.527.767.821)` × 2» (docs/tarea-relevo-576.md §12;
  §9 para el objeto en curso `SkeletalMesh Engine.Default__SkeletalMesh`); docs/plan-brecha-tipos.md
  (`ObjectProperty Core.Default__ObjectProperty`, petición de 4294967276);
  docs/crimecraft-u-serializacion.md §10.
- **Código:** (en `UnAnsi.cpp`; el rastro lo alimenta código auxiliar en `UnLinker.cpp`, abajo)
```cpp
#include <intrin.h>

extern const TCHAR* GObjetoEnCurso;
extern const TCHAR* GHistoria[6];
extern INT GHistoriaPos;
extern INT GUltimaLectura;
extern const TCHAR* GUltimoFichero;
extern INT  GLecturaPos[];  extern UINT GLecturaVal[];  extern INT GLecturaLen[];
extern INT  GLecturaIdx;

static void GEscribeAnsiCrudo( FILE* F, const TCHAR* S )
{
	if( !S ) { fputs( "(ninguno)", F ); return; }
	while( *S ) { fputc( *S < 128 ? (char)( *S ) : '?', F ); S++; }
}

static void GRegistraPeticion( const char* Via, DWORD Count, void* Llamante )
{
	if( Count < 1024 * 1024 ) return;
	if( FILE* F = fopen( "binned.log", "a" ) )
	{
		fprintf( F, "[PETICION] %-10s size=%u (%u KB)  llamante=0x%08X  base_modulo=0x%08X\n",
			Via, Count, Count / 1024, (UINT)Llamante, (UINT)GetModuleHandle(NULL) );
		if( Count > 1024u * 1024u * 1024u )
		{
			fprintf( F, "[PETICION]   *** TAMANO ABSURDO *** objeto en curso: " );
			GEscribeAnsiCrudo( F, GObjetoEnCurso ); fprintf( F, "\n" );
			fprintf( F, "[PETICION]   historia de precargas, de fuera hacia dentro:\n" );
			for( INT i = 0; i < 6; i++ )
			{
				INT const k = ( GHistoriaPos + i ) % 6;
				fprintf( F, "[PETICION]     %d: ", i ); GEscribeAnsiCrudo( F, GHistoria[k] ); fprintf( F, "\n" );
			}
			fprintf( F, "[PETICION]   ultima lectura: posicion=%d  fichero=", GUltimaLectura );
			GEscribeAnsiCrudo( F, GUltimoFichero ); fprintf( F, "\n" );
			fprintf( F, "[PETICION]   ultimas 60000 lecturas (pos, bytes, tamano):\n" );
			for( INT i = 0; i < 60000; i++ )
			{
				INT const k = ( GLecturaIdx + i ) % 60000;
				fprintf( F, "[PETICION]     pos=%-10d val=0x%08X tam=%d\n", GLecturaPos[k], GLecturaVal[k], GLecturaLen[k] );
			}
		}
		fflush( F ); fclose( F );
	}
}

// primera línea de appMalloc / appRealloc:
//   GRegistraPeticion( "appMalloc",  Count, _ReturnAddress() );
//   GRegistraPeticion( "appRealloc", Count, _ReturnAddress() );
```
  Código auxiliar en `UnLinker.cpp` (también QUITADO): el rastro de precargas, puesto al
  principio de `ULinkerLoad::Preload` tras el `check(Object)`, y el anillo de lecturas, en
  `ULinkerLoad::Serialize` alrededor de `Loader->Serialize`:
```cpp
static UObject* GObjetoEnPrecarga = NULL;            // también lo usan [IDX] y [PRELOAD-NULO]
static FString  GObjetoEnCursoStr;                    // mantiene vivo el FString (no apuntar a un temporal)
const TCHAR*    GObjetoEnCurso = NULL;
#define GHISTORIA_N 6
static FString  GHistoriaStr[GHISTORIA_N];
const TCHAR*    GHistoria[GHISTORIA_N] = { NULL, NULL, NULL, NULL, NULL, NULL };
INT             GHistoriaPos = 0;                     // sin static: lo lee UnAnsi.cpp

// en Preload, tras check(Object):
GObjetoEnPrecarga = Object;
GObjetoEnCursoStr = Object ? Object->GetFullName() : FString();
GObjetoEnCurso = *GObjetoEnCursoStr;
GHistoriaStr[GHistoriaPos] = GObjetoEnCursoStr;
GHistoria[GHistoriaPos] = *GHistoriaStr[GHistoriaPos];
GHistoriaPos = (GHistoriaPos + 1) % GHISTORIA_N;

INT GUltimaLectura = -1;
const TCHAR* GUltimoFichero = NULL;
#define GLECTURAS_N 60000                              // 16 -> 512 -> 60000; casar con UnAnsi.cpp
INT  GLecturaPos[GLECTURAS_N];
UINT GLecturaVal[GLECTURAS_N];
INT  GLecturaLen[GLECTURAS_N];
INT  GLecturaIdx = 0;

// en ULinkerLoad::Serialize( void* V, INT Length ):
INT const PosAntes = Loader ? Loader->Tell() : -1;
//   ... Loader->Serialize( V, Length ); ...
GUltimaLectura = PosAntes;
GUltimoFichero = *Filename;
UINT Valor = 0;
if( V && Length >= 4 ) appMemcpy( &Valor, V, 4 );
GLecturaPos[GLecturaIdx] = PosAntes;
GLecturaVal[GLecturaIdx] = Valor;
GLecturaLen[GLecturaIdx] = Length;
GLecturaIdx = ( GLecturaIdx + 1 ) % GLECTURAS_N;
```
- **¿Sirve para otro juego UE3?:** sí, y es de las más rentables: un paquete de otra versión
  (o de otro licenciatario) que se lee con el formato equivocado produce justo esto, un contador
  basura y una reserva absurda. Ojo al coste: `GetFullName()` en cada `Preload` y una escritura
  por lectura; activarla sólo para cazar el fallo. El 60000 tiene que coincidir a mano en los dos
  ficheros.
- **Estado:** QUITADA (función, helper, externs, `#include <intrin.h>`, las dos llamadas; y en
  `UnLinker.cpp` el rastro de precargas y el anillo de lecturas, que sólo existían para ella).

### [PKG]
- **Dónde va:** en `ULinkerLoad::SerializePackageFileSummary`: una marca «abriendo» antes de
  `*this << Summary`; una línea «resumen» con los campos del `FPackageFileSummary` tras las
  comprobaciones de versión; y marcas antes/después de cada uno de los tres `Empty()` que
  dimensionan `ImportMap`, `ExportMap` y `NameMap`, más «fin» al poner
  `bHasSerializedPackageFileSummary`.
- **Qué pregunta responde:** ¿la reserva que falla ocurre DENTRO de esta función (un contador del
  resumen absurdo) o después? Y de paso: qué versión/licensee/motor tiene CADA paquete que se abre.
- **Qué encontró:** `[PKG] fin` antes de la reserva fatal: refutó que `SerializePackageFileSummary`
  pidiera los 2,9 GB (hipotesis-refutadas.md, registro 5; docs/espacio-direcciones.md «Un falso
  positivo que conviene no repetir»; docs/plan-reparacion.md). Y se convirtió en el medidor de
  versiones: «no hay dato entre 577 y 827» (docs/la-carga.md; docs/plan-brecha-tipos.md;
  docs/crimecraft-u-serializacion.md §9: `CrimeCraft.u` VerF=576 Lic=5 Engine=4701 CookedContent=87).
- **Código:**
```cpp
static void GEscribeAnsi( FILE* F, const TCHAR* S )   // compartido con [IDX]
{
	while( S && *S ) { fputc( *S < 128 ? (char)( *S ) : '?', F ); S++; }
}

static void GMarco( const char* Marca, const TCHAR* Fichero, INT A, INT B, INT C )
{
	if( FILE* F = fopen( "binned.log", "a" ) )
	{
		fprintf( F, "[PKG] %-18s ", Marca );
		GEscribeAnsi( F, Fichero );
		fprintf( F, "  (%i, %i, %i)\n", A, B, C );
		fflush( F ); fclose( F );
	}
}

// antes de leer el resumen:
GMarco( "abriendo", *Filename, 0, 0, 0 );

// tras las comprobaciones de versión, antes de dimensionar los mapas:
if( FILE* FP = fopen( "binned.log", "a" ) )
{
	fprintf( FP, "[PKG] resumen VerF=%i Lic=%i Engine=%i CookedContent=%i Flags=0x%08X  Name=%i@%i Export=%i@%i Import=%i@%i  Header=%i\n",
		Summary.GetFileVersion(), Summary.GetFileVersionLicensee(),
		Summary.EngineVersion, Summary.CookedContentVersion, Summary.PackageFlags,
		Summary.NameCount, Summary.NameOffset, Summary.ExportCount, Summary.ExportOffset,
		Summary.ImportCount, Summary.ImportOffset, Summary.TotalHeaderSize );
	fflush( FP ); fclose( FP );
}
GMarco( "antes-Import", *Filename, Summary.ImportCount, 0, 0 );
// ... tras cada Empty(): GMarco( "tras-Import" / "tras-Export" / "tras-Name", *Filename, 0, 0, 0 );
// ... tras marcar el resumen como leído: GMarco( "fin", *Filename, 0, 0, 0 );
```
- **¿Sirve para otro juego UE3?:** sí, y la línea «resumen» sola ya vale la pena: da
  `Version`/`LicenseeVersion`/`EngineVersion`/`CookedContentVersion` de cada paquete cargado, que
  es lo primero que hay que saber al portar contenido de otro juego. Las marcas antes/después son
  la técnica general para delimitar un fallo sin fiarse de la pila.
- **Estado:** QUITADA (helpers, `#include <stdio.h>`/`<intrin.h>` que sólo usaban estas sondas,
  comentarios y las siete llamadas).

### [PRELOAD-NULO]
- **Dónde va:** en `ULinkerLoad::Preload`, inmediatamente antes de `check(Object)`, sólo si
  `Object == NULL`.
- **Qué pregunta responde:** quién llama a `Preload(NULL)` — da el llamante con
  `_ReturnAddress()` y el último objeto precargado; se resuelve con
  `tools/resuelve-direccion.py --sonda "[PRELOAD-NULO]"` contra el `.map`.
- **Qué encontró:** `llamante=0x005A72B0 -> UStructProperty::Link`, que hace `Ar.Preload(Struct)`
  sin guarda con un `Struct` nulo (docs/crimecraft-u-serializacion.md §17; docs/tarea-10-ramas.md;
  docs/tarea-relevo-576.md §49.2). Tras los arreglos quedó en 0 (docs/plan-brecha-tipos.md).
  Registrar el nulo y SEGUIR se probó y fue peor: el `check` es la pantalla correcta.
- **Código:**
```cpp
if (Object == NULL)
{
	debugf( NAME_Log,
		TEXT("[PRELOAD-NULO] Preload(NULL); llamante=0x%08X base_modulo=0x%08X ultimo_en_curso=%s"),
		(UINT)(UINT_PTR)_ReturnAddress(), (UINT)(UINT_PTR)GetModuleHandle(NULL),
		GObjetoEnPrecarga ? *GObjetoEnPrecarga->GetFullName() : TEXT("(ninguno)") );
}
// (GObjetoEnPrecarga: ver el código auxiliar de [PETICION])
```
- **¿Sirve para otro juego UE3?:** sí: cualquier referencia que no resuelve (clase o struct que
  falta en el `.u` propio) acaba en `Preload(NULL)`; la sonda nombra al llamante en vez de un
  assert anónimo.
- **Estado:** QUITADA.

### [COPIA-COCINADA]
- **Dónde va:** en `ULinkerLoad::CreateExport`, rama del editor para exportaciones forzadas
  (`EF_ForcedExport`): cuando `StaticLoadObject` NO encuentra el objeto en su paquete original y
  se decide usar la copia cocinada que trae el propio mapa.
- **Qué pregunta responde:** qué objetos del mapa se están resolviendo por la ruta de respaldo de
  T6.4 (copia cocinada del mapa en vez del paquete original del SDK).
- **Qué encontró:** no hay registro en docs/TASKS/hipótesis con esta etiqueta. Es la traza del
  arreglo T6.4 (5/12; ver comentarios «CrimeCraft (T6.4)» y docs/los-paquetes.md §3).
- **Código:**
```cpp
debugf(NAME_Log, TEXT("[COPIA-COCINADA] %s: no esta en su paquete original; se usa la copia del mapa"), *GetExportFullName(Index));
```
- **¿Sirve para otro juego UE3?:** sí, si se porta el mismo arreglo (editor abriendo mapas
  cocinados con paquetes del SDK de otra versión); sin el arreglo no tiene sentido.
- **Estado:** SE QUEDA. Es parte del arreglo T6.4 (va dentro de la rama que cambia el
  comportamiento, junto a `bUsaCopiaCocinada = TRUE`) y avisa de una ruta de respaldo, igual que
  `[PAQUETE-JUEGO]`, que está protegida. No es una sonda de diagnóstico temporal.

### [CDO]
- **Dónde va:** en `ULinkerLoad::CreateExport`, en la rama `Template == NULL`, justo antes de
  forzar el objeto por defecto de la clase, cuya rama de superclase llama a
  `GetSuperClass()->GetDefaultObject()` sin comprobar NULL.
- **Qué pregunta responde:** qué CDO va a provocar una violación de acceso porque su clase no tiene
  superclase (o no hay `LoadClass`). Habla sólo cuando va a pasar; acotada a 40.
- **Qué encontró:** dio nombre al «Fatal error!» mudo del 5/10: `CrimeCraft.CCReplicationStats`,
  cuyo padre `Engine.ReplicationStatsBase` no existe en el Engine.u del SDK (docs/tarea-relevo-576.md
  §26.1). Tras reponer la clase, `[CDO]` = 0: el fallo «no se movió, se fue» (§26.5); más tarde
  nombró `Default__CCAnimObjectProfileBase`. También docs/guia-reponer-clases.md.
- **Código:**
```cpp
if( LoadClass == NULL
	|| ( (Export.ObjectFlags & RF_ClassDefaultObject) != 0
		&& LoadClass->GetFName() != NAME_Object
		&& LoadClass->GetSuperClass() == NULL ) )
{
	static INT GVecesCdo = 0;
	if( GVecesCdo < 40 )
	{
		GVecesCdo++;
		debugf( NAME_Warning, TEXT("[CDO] %s: LoadClass=%s SuperIndex=%i -- la rama de la superclase va a recibir NULL"),
			*Export.ObjectName.ToString(),
			(LoadClass != NULL) ? *LoadClass->GetFullName() : TEXT("(NULL)"),
			Export.SuperIndex );
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, siempre que se cargue un `.u` de un juego contra el
  Engine/Core de otra build: las clases base que el licenciatario añadió a Engine faltan, y el
  síntoma es un crash sin mensaje. Convierte el crash en una lista de clases a reponer.
- **Estado:** QUITADA.

### [SUPER-NULO]
- **Dónde va:** en `ULinkerLoad::CreateExport`, justo después de asignar
  `SuperStruct = IndexToObject(Export.SuperIndex)` a una `UStruct`/`UClass` recién creada.
- **Qué pregunta responde:** qué clase se queda sin superclase y cuál era el padre buscado —
  `IndexToObject`/`CreateImport` devuelven NULL sin avisar y el fallo aparece mucho después.
- **Qué encontró:** 29 → 27 → 25 clases a medida que se reponían padres, p. ej.
  `CrimeCraft.CCSkeletalMeshDynamicDiffStore` → `Engine.SkeletalMeshDynamicDiffStoreBase`
  (docs/tarea-relevo-576.md §26.5; docs/guia-reponer-clases.md).
- **Código:**
```cpp
if( ((UStruct*)Export._Object)->SuperStruct == NULL )
{
	static INT GVecesSuperNulo = 0;
	if( GVecesSuperNulo < 40 )
	{
		GVecesSuperNulo++;
		FString NombreSuper;
		if ( IS_IMPORT_INDEX(Export.SuperIndex) )
			NombreSuper = GetImportFullName( -Export.SuperIndex - 1 );
		else if ( Export.SuperIndex > 0 )
			NombreSuper = GetExportFullName( Export.SuperIndex - 1 );
		debugf( NAME_Warning, TEXT("[SUPER-NULO] %s: SuperIndex=%i -> NULL  (buscado: %s)"),
			*Export._Object->GetFullName(), Export.SuperIndex,
			NombreSuper.Len() ? *NombreSuper : TEXT("?") );
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, es la pareja de `[CDO]` y la mejor de las dos: da la lista
  completa de clases base que faltan, en el sitio, con el nombre buscado.
- **Estado:** QUITADA.

### [IDX]
- **Dónde va:** en `ULinkerLoad::IndexToObject`, rama `Index > 0` con índice de exportación
  inválido, justo antes del `appErrorf` de «ExportIndex» («Bad export index N/M»).
- **Qué pregunta responde:** quién pasa el índice basura (`_ReturnAddress()`), dónde está el
  archivo (`Tell()`), si la posición cae dentro del export que se está deserializando
  (`GSerializedExportIndex`, `SerialOffset/SerialSize`) — basura semántica dentro del objeto vs.
  desincronización estructural — y qué objeto se estaba precargando.
- **Qué encontró:** `Index=777570672 ... Tell=0` con `precargando(ultimo): Function
  Core.Default__Function` y «sin export en curso»: la lectura venía de otro archivo en la posición
  0 (docs/crimecraft-u-serializacion.md §3 y §11; causa en §12: guion con `storage=0`). Una lección
  de la propia sonda: imprimir `wchar_t*` con `%s` daba sólo la primera letra (aviso C4477
  ignorado; docs/log.md). Después dejó de disparar (docs/plan-brecha-tipos.md).
- **Código:**
```cpp
if( FILE* FP = fopen( "binned.log", "a" ) )
{
	INT Pos = Tell();
	fprintf( FP, "[IDX] Index=%i (0x%08X)  ExportMap=%i  ImportMap=%i  NameMap=%i  Tell=%i  llamante=0x%08X  ",
		(INT)Index, (UINT)Index, ExportMap.Num(), ImportMap.Num(), NameMap.Num(), Pos, (UINT)_ReturnAddress() );
	GEscribeAnsi( FP, *Filename ); fputs( "\n", FP );
	if( GSerializedExportLinker == this && ExportMap.IsValidIndex( GSerializedExportIndex ) )
	{
		const FObjectExport& E = ExportMap( GSerializedExportIndex );
		fprintf( FP, "[IDX]   export=%i  SerialOffset=%i  SerialSize=%i  Tell-SerialOffset=%i  ",
			GSerializedExportIndex, E.SerialOffset, E.SerialSize, Pos - E.SerialOffset );
		GEscribeAnsi( FP, *GetExportPathName( GSerializedExportIndex ) ); fputs( "\n", FP );
	}
	else
	{
		fprintf( FP, "[IDX]   sin export en curso: mismoLinker=%i  indiceSerializado=%i\n",
			(GSerializedExportLinker == this) ? 1 : 0, GSerializedExportIndex );
	}
	fputs( "[IDX]   precargando(ultimo): ", FP );
	if( GObjetoEnPrecarga )
	{
		GEscribeAnsi( FP, *GObjetoEnPrecarga->GetFullName() );   // NO %s: es wchar_t*
		fputs( "  class=", FP );
		if( GObjetoEnPrecarga->GetClass() ) GEscribeAnsi( FP, *GObjetoEnPrecarga->GetClass()->GetFullName() );
		fprintf( FP, "  flags=0x%08X", (UINT)GObjetoEnPrecarga->GetFlags() );
	}
	else fputs( "(ninguno)", FP );
	fputs( "\n", FP );
	fflush( FP ); fclose( FP );
}
// (GEscribeAnsi: ver [PKG]; GObjetoEnPrecarga: ver [PETICION])
```
- **¿Sirve para otro juego UE3?:** sí: «Bad export index» es el síntoma típico de leer un paquete
  con el formato de otra versión; distinguir «dentro del export» de «fuera» ahorra días.
- **Estado:** QUITADA (el `if` vuelve a la forma original de una sola línea con `appErrorf`).

### [REF]
- **Dónde va:** en `ULinkerLoad::operator<<( UObject*& )`, después de copiar el objeto resuelto a
  la referencia de salida y antes del `return`.
- **Qué pregunta responde:** qué devuelve el resolvedor para un índice concreto (sobre todo
  negativos = importaciones) y qué import es. Filtrada a mano por versión (`Ver() < 700`) y por una
  ventana de posiciones del fichero (≈18.755.000–18.759.500) donde estaba el export problemático
  (`CoverHint`); acotada a 60.
- **Qué encontró:** que la referencia se leía de OTRO archivo (`Loader != this`) en la posición 0;
  llevó a la causa del guion con `storage=0` (docs/crimecraft-u-serializacion.md §12). Tras el
  arreglo, 0 disparos.
- **Código:**
```cpp
{
	static INT GVecesRef = 0;
	INT const PosRef = (INT)Ar.Tell();
	if( Ar.Ver() < 700 && PosRef > 18755000 && PosRef < 18759500 && GVecesRef < 60 )
	{
		GVecesRef++;
		debugf( NAME_Warning, TEXT("[REF] pos=%-10i indice=%-10i -> 0x%08X  import=%i/%i  %s"),
			PosRef, Index, (INT)Temporary,
			(Index < 0) ? (-Index - 1) : -1, ImportMap.Num(),
			(Temporary != NULL) ? *Temporary->GetFullName() : TEXT("(NULL)") );
	}
}
```
- **¿Sirve para otro juego UE3?:** sí como técnica (sonda de ventana: filtrar por posición del
  fichero para no inundar el log), pero los números de la ventana son de este paquete y hay que
  cambiarlos.
- **Estado:** QUITADA.

### [NOMBRE]
- **Dónde va:** en `ULinkerLoad::operator<<( FName& )`, dentro del `if( !NameMap.IsValidIndex(...) )`,
  antes del `appErrorf("Bad name index")`.
- **Qué pregunta responde:** qué bytes rodean al índice de nombre malo: retrocede 32 bytes, vuelca
  64 en hex y vuelve a la posición. Permite mirar la estructura a mano sin adivinarla (p. ej.
  distinguir un desplazamiento de un byte de un `<< 1` de `NAME_INDEX_SHIFT`).
- **Qué encontró:** sirvió durante la cobertura del corpus; con el arreglo del enum pasó de
  «dispara» a 0 (docs/tarea-relevo-576.md §23).
- **Código:**
```cpp
INT const Pos = (INT)Ar.Tell();      // ya apunta DETRÁS del índice: ocupa [Pos-4, Pos-1]
if( Pos >= 32 )
{
	BYTE Vuelta[64];
	Ar.Seek( Pos - 32 );
	Ar.Serialize( Vuelta, 64 );
	debugf( NAME_Warning, TEXT("[NOMBRE] *** indice malo %i/%i  leido_en=%i  (el indice ocupa %i..%i)"),
		NameIndex, NameMap.Num(), Pos, Pos - 4, Pos - 1 );
	for( INT k = 0; k < 64; k += 16 )
	{
		debugf( NAME_Warning,
			TEXT("[NOMBRE]   %i: %02X %02X %02X %02X %02X %02X %02X %02X  %02X %02X %02X %02X %02X %02X %02X %02X"),
			Pos - 32 + k,
			Vuelta[k+0],  Vuelta[k+1],  Vuelta[k+2],  Vuelta[k+3],
			Vuelta[k+4],  Vuelta[k+5],  Vuelta[k+6],  Vuelta[k+7],
			Vuelta[k+8],  Vuelta[k+9],  Vuelta[k+10], Vuelta[k+11],
			Vuelta[k+12], Vuelta[k+13], Vuelta[k+14], Vuelta[k+15] );
	}
	Ar.Seek( Pos );
}
```
- **¿Sirve para otro juego UE3?:** sí, sin cambios: «Bad name index» es el síntoma más común de
  desincronización al leer un paquete de otra versión, y el volcado hex es lo que permite
  localizar el campo que sobra o falta.
- **Estado:** QUITADA.

### [RHI]
- **Dónde va:** en `RHIInit` (`DynamicRHI.cpp`): una línea en cada rama de elección de API
  (D3D11 / OpenGL / D3D9) antes de crear el RHI, y una línea «FINAL» tras `check(GDynamicRHI)`,
  seguida de `GLog->Flush()`.
- **Qué pregunta responde:** qué RHI se crea de verdad y si es el nulo — para descartar
  explicaciones fáciles de «el editor nunca muestra nada».
- **Qué encontró:** `rama D3D9`, `GUsingNullRHI=0`: NO es el RHI nulo ni falta de driver
  (docs/tarea-relevo-576.md §40.5; docs/plan-editor-vivo.md A.3.4).
- **Código:**
```cpp
// en cada rama, antes de crear el RHI:
debugf( NAME_Warning, TEXT("[RHI] rama D3D11") );
debugf( NAME_Warning, TEXT("[RHI] rama OpenGL  (bForceOpenGL=%i  bAllowOpenGL=%i)"), bForceOpenGL?1:0, bAllowOpenGL?1:0 );
debugf( NAME_Warning, TEXT("[RHI] rama D3D9") );

// tras check(GDynamicRHI):
debugf( NAME_Warning,
	TEXT("[RHI] FINAL: GDynamicRHI=%08X  GUsingNullRHI=%i  GForcedRenderMode=%i (0=DX9 1=DX11 2=NONE)  bAllowOpenGL=%i"),
	(DWORD)(SIZE_T)GDynamicRHI, GUsingNullRHI ? 1 : 0, (INT)GForcedRenderMode,
	GSystemSettings.bAllowOpenGL ? 1 : 0 );
GLog->Flush();
```
- **¿Sirve para otro juego UE3?:** sí, para cualquier build de UE3 de PC que arranca sin imagen
  (pantalla negra, editor vacío): una corrida dice qué API y si es nulo.
- **Estado:** QUITADA (el fichero queda idéntico al de Epic).

## El editor y el mundo (`Engine`, `UnrealEd`, `WinDrv`)

### [DRAW]
- **Dónde va:** `FViewport::Draw`, en la primera línea del cuerpo, antes de la guarda de
  reentrada (`bReentrant`).
- **Qué pregunta responde:** si la cadena invalidación → `WM_PAINT` → mensaje diferido llega
  de verdad a dibujar. El latido (`EVT_IDLE`) y la invalidación ya estaban medidos; faltaba
  saber si el viewport se dibujaba.
- **Qué encontró:** antes del tick del editor, sólo **2** dibujos frente a ~600
  invalidaciones; con el tick, **`[DRAW] 500+` a 20 Hz** (`docs/plan-editor-vivo.md`).
  Después, `[DRAW] #2` como última línea de las 13 muertes silenciosas — que resultó ser
  «último testigo», no el sitio del fallo (`docs/plan-build-y-mapas.md`,
  `docs/plan-callback-fatal.md`).
- **Código:**
```cpp
{
	static INT GVecesDraw = 0;
	GVecesDraw++;
	if( GVecesDraw <= 3 || (GVecesDraw % 100) == 0 )
	{
		debugf( NAME_Warning, TEXT("[DRAW] #%i  viewport=%08X  tam=%ix%i  present=%i"),
			GVecesDraw, (DWORD)(SIZE_T)this, SizeX, SizeY, bShouldPresent?1:0 );
		GLog->Flush();
	}
}
```
- **¿Sirve para otro juego UE3?:** sí. `FViewport::Draw` es común a todas las ramas UE3; el
  muestreo (3 primeras + 1 de cada 100) la deja barata en un bucle de 20–60 Hz. Útil siempre
  que un viewport se quede negro.
- **Estado:** QUITADA.

### [PINCEL]
- **Dónde va:** `ULevel::GetBrush`, después del `Cast<ABrush>( Actors(1) )` y antes de los
  `checkMsg` que exigen pincel. Sólo habla si el cast da NULL, y como mucho 8 veces.
- **Qué pregunta responde:** qué hay realmente en `Actors(0)`/`Actors(1)` cuando el editor
  muere en el `checkMsg( DefaultBrush != NULL )`. El editor asume que `Actors(1)` es el pincel
  por defecto; en un mapa cocinado el cooker lo quita por ser editor-only.
- **Qué encontró:** disparó a los 126,32 s sobre `city05.TheWorld:PersistentLevel` con
  `Actors.Num()=728`: `Actors(1)` es NULL, el pincel no está porque es editor-only
  (`docs/tarea-relevo-576.md` §27.9). Tras el arreglo de subniveles, **0 disparos**
  (`docs/plan-editor-vivo.md`).
- **Código:**
```cpp
if( DefaultBrush == NULL )
{
	static INT GVecesPincel = 0;
	if( GVecesPincel < 8 )
	{
		GVecesPincel++;
		UObject* A0 = (Actors.Num() > 0) ? Actors(0) : NULL;
		UObject* A1 = (Actors.Num() > 1) ? Actors(1) : NULL;
		debugf( NAME_Warning,
			TEXT("[PINCEL] %s: Actors.Num()=%i  Actors(0)=%s  Actors(1)=%s  -> NO es un ABrush"),
			*GetName(), Actors.Num(),
			A0 ? *A0->GetFullName() : TEXT("(NULL)"),
			A1 ? *A1->GetFullName() : TEXT("(NULL)") );
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, para cualquiera que intente abrir mapas **cocinados**
  en el editor: la convención «`Actors(1)` es el pincel» se rompe en todos.
- **Estado:** QUITADA.

### [PINCEL-SUB]
- **Dónde va:** `AWorldInfo::LoadSecondaryLevels`, dentro del arreglo nuestro que crea el
  pincel por defecto de un subnivel recién cargado (cambiando `GWorld` y `CurrentLevel`
  mientras dura `SpawnBrush()`). Tres líneas: al detectar que falta el pincel, tras crearlo
  y moverlo al índice 1, y si `SpawnBrush()` devuelve NULL.
- **Qué pregunta responde:** si el arreglo corre para cada subnivel, y si el pincel queda en
  `Actors(1)`.
- **Qué encontró:** confirma el diagnóstico — `PersistentLevel: Actors.Num()=728 -> se crea
  el pincel del subnivel`, y los dos subniveles de `City05_HQ` acaban con
  `Actors(1)=Brush_3` / `Brush_4` (`docs/tarea-relevo-576.md` §27.13; `docs/plan-editor-vivo.md`).
- **Código:** (sólo los logs; el arreglo se queda en el motor)
```cpp
// al entrar en la rama "falta el pincel"
debugf( NAME_Warning,
	TEXT("[PINCEL-SUB] %s (outer=%s): Actors.Num()=%i  Actors(1)=%s  -> se repara"),
	*SubNivel->GetName(),
	SubNivel->GetOuter() ? *SubNivel->GetOuter()->GetName() : TEXT("<sin outer>"),
	SubNivel->Actors.Num(),
	(SubNivel->Actors.Num() >= 2 && SubNivel->Actors(1)) ? *SubNivel->Actors(1)->GetName() : TEXT("NULL") );

// tras crear el pincel, colocarlo en el índice 1 y SortActorList()
debugf( NAME_Warning,
	TEXT("[PINCEL-SUB] pincel creado: indice %i de %i, Actors(1)=%s"),
	IndicePincel, SubNivel->Actors.Num(),
	SubNivel->Actors.Num() >= 2 ? *SubNivel->Actors(1)->GetName() : TEXT("NULL") );

// rama else de "NuevoPincel != NULL"
debugf( NAME_Warning, TEXT("[PINCEL-SUB] SpawnBrush() devolvio NULL") );
```
- **¿Sirve para otro juego UE3?:** sí, junto con el arreglo: cualquier juego con
  `LevelStreaming` cocinado que se abra en el editor tendrá subniveles sin pincel.
- **Estado:** QUITADA (sólo los tres `debugf` y la rama `else` vacía; el arreglo del pincel
  del subnivel sigue intacto).

### [ADDTOWORLD]
- **Dónde va:** `UWorld::AddToWorld`, tras el paso que enruta `BeginPlay` a las secuencias y
  antes de `SortActorList`, fuera de cualquier `if` de paso incremental. Hasta 12 disparos.
- **Qué pregunta responde:** si los subniveles pasan por `AddToWorld` (donde el plan quería
  poner el arreglo del pincel, porque ahí `GWorld` es el mundo en curso).
- **Qué encontró:** **CERO disparos** en toda la corrida: en el editor de `City05_HQ` los
  subniveles no pasan por `AddToWorld` («load, but NOT associate»). La predicción del plan
  quedó refutada y el arreglo se movió a `LoadSecondaryLevels`
  (`docs/tarea-relevo-576.md` §29.1 y §30.1; `docs/plan-editor-vivo.md`).
- **Código:**
```cpp
{
	static INT GVecesAddToWorld = 0;
	if( GVecesAddToWorld < 12 )
	{
		GVecesAddToWorld++;
		debugf( NAME_Warning,
			TEXT("[ADDTOWORLD] %s (outer=%s): Actors.Num()=%i  Actors(1)=%s  yaOrdenado=%i  yaMovido=%i"),
			*Level->GetName(),
			Level->GetOuter() ? *Level->GetOuter()->GetName() : TEXT("<sin outer>"),
			Level->Actors.Num(),
			(Level->Actors.Num() >= 2 && Level->Actors(1)) ? *Level->Actors(1)->GetName() : TEXT("NULL"),
			Level->bAlreadySortedActorList ? 1 : 0,
			Level->bAlreadyMovedActors ? 1 : 0 );
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, como sonda de «¿este camino se ejecuta?» antes de
  poner un arreglo en `AddToWorld`. Lección general: una sonda de presencia antes del arreglo
  evita escribir código muerto que parece funcionar.
- **Estado:** QUITADA (con el comentario que explicaba un arreglo que nunca vivió ahí).

### [VFTAB]
- **Dónde va:** `ULocalPlayer::FinishDestroy`, primera línea, **fuera** del `if( !IsTemplate() )`
  a propósito (para ver también las plantillas).
- **Qué pregunta responde:** cuándo se pone a cero el puntero a la tabla virtual del
  subobjeto `FObserverInterface` (propiedad `VfTable_FObserverInterface`, `+0x60`), porque
  `RemoveObserver()` muere haciendo `call [eax+0Ch]` sobre él.
- **Qué encontró:** el mismo objeto tiene la tabla viva a 1,13 s y a cero a 79,39 s
  (`docs/tarea-relevo-576.md` §36.5, `docs/plan-editor-vivo.md`). El culpable que se dedujo
  (`ExitProperties`) resultó falso: el que escribía el cero era el `appMemzero` de
  `UObject::InitProperties`, descomentado por nosotros — **registro nº 99** de
  `hipotesis-refutadas.md`.
- **Código:**
```cpp
{
	const INT DespVfTab = (INT)( (BYTE*)(FObserverInterface*)this - (BYTE*)this );
	debugf( NAME_Warning,
		TEXT("[VFTAB] this=%08X en +%i vale %08X   (IsTemplate=%i)"),
		(DWORD)(SIZE_T)this, DespVfTab,
		*(DWORD*)( (BYTE*)this + DespVfTab ),
		IsTemplate() ? 1 : 0 );
	GLog->Flush();
}
```
- **¿Sirve para otro juego UE3?:** sí, como patrón: leer el vptr de un subobjeto con herencia
  múltiple (`(Base*)this - this`) en el destructor/`FinishDestroy` sirve para cualquier
  «muere en una llamada virtual al apagar». El desplazamiento sale del compilador, no se
  codifica a mano.
- **Estado:** QUITADA.

### [FINPLAYER]
- **Dónde va:** `ULocalPlayer::FinishDestroy`, frase por frase: al entrar en la rama
  no-plantilla, antes/después de `ViewState->Destroy()` (y en la rama de `ViewState` NULL),
  antes/después de `RemoveObserver()`, antes de `Super::FinishDestroy()` y al final.
  Cada línea con `GLog->Flush()`.
- **Qué pregunta responde:** cuál de las frases de `FinishDestroy` es la que mata al cerrar
  el editor (pila: `ULocalPlayer::FinishDestroy +0xCE` ← `ConditionalFinishDestroy` ←
  `IncrementalPurgeGarbage` ← `StaticExit`). «La última línea del log es la frase que mata»,
  y para eso hace falta el `Flush`.
- **Qué encontró:** última línea `-> RemoveObserver()  GWorld=319EB100` y nunca
  `<- RemoveObserver() OK` (§32.2), lo que llevó a [APAGADO]. Luego, que la caída era una
  **doble `FinishDestroy`** sobre la misma dirección (`... FIN` a 1,05 s y otra vez
  `-> RemoveObserver()` a 110,11 s) (`docs/tarea-relevo-576.md` §32.3). Desemboca en el
  **registro nº 99**.
- **Código:**
```cpp
// al entrar en if( !IsTemplate() )
debugf( NAME_Warning, TEXT("[FINPLAYER] this=%08X: entra  ViewState=%08X  GWorld=%08X"), (DWORD)(SIZE_T)this, (DWORD)(SIZE_T)ViewState, (DWORD)(SIZE_T)GWorld );
GLog->Flush();
// rama ViewState == NULL
debugf( NAME_Warning, TEXT("[FINPLAYER] this=%08X: ViewState es NULL -> se salta el Destroy()"), (DWORD)(SIZE_T)this );
// alrededor de ViewState->Destroy()
debugf( NAME_Warning, TEXT("[FINPLAYER] this=%08X: -> ViewState->Destroy()"), (DWORD)(SIZE_T)this );
GLog->Flush();
debugf( NAME_Warning, TEXT("[FINPLAYER] this=%08X: <- Destroy() OK"), (DWORD)(SIZE_T)this );
GLog->Flush();
// antes y después de RemoveObserver()
debugf( NAME_Warning, TEXT("[FINPLAYER] this=%08X: -> RemoveObserver()  GWorld=%08X"), (DWORD)(SIZE_T)this, (DWORD)(SIZE_T)GWorld );
GLog->Flush();
debugf( NAME_Warning, TEXT("[FINPLAYER] this=%08X: <- RemoveObserver() OK"), (DWORD)(SIZE_T)this );
GLog->Flush();
// antes y después de Super::FinishDestroy()
debugf( NAME_Warning, TEXT("[FINPLAYER] this=%08X: -> Super::FinishDestroy()"), (DWORD)(SIZE_T)this );
GLog->Flush();
debugf( NAME_Warning, TEXT("[FINPLAYER] this=%08X: FIN"), (DWORD)(SIZE_T)this );
GLog->Flush();
```
- **¿Sirve para otro juego UE3?:** sí. El patrón «una línea con `Flush` antes y después de
  cada llamada» es el instrumento más barato para una muerte en el apagado. Imprimir `this`
  es lo que destapó la doble destrucción: sin la dirección no se ve que es el mismo objeto.
- **Estado:** QUITADA. **El arreglo se queda:** la guarda `if( ViewState != NULL )` antes de
  `ViewState->Destroy()` (Epic lo llama sin guarda) sigue en el motor, ahora sin las ramas de
  log, con un comentario de una línea.

### [PROPS]
- **Dónde va:** `ULocalPlayer::FinishDestroy`, justo antes de `RemoveObserver()`. Hasta 3
  objetos.
- **Qué pregunta responde:** si los `Offset` de las propiedades declaradas de `ULocalPlayer`
  coinciden con el layout C++ — porque si no, `ExitProperties` escribiría ceros fuera de
  sitio — y dónde está el subobjeto `FObserverInterface`.
- **Qué encontró:** `sizeof(ULocalPlayer)=932` y `PropertiesSize=932` **coinciden**;
  `FObserverInterface` en `+96`, `ViewState` en `+144`, y `VfTable_FObserverInterface` es
  una propiedad declarada en `+96` (`docs/tarea-relevo-576.md` §36.1,
  `docs/plan-editor-vivo.md`). Base del registro nº 99.
- **Código:**
```cpp
{
	static INT GVecesProps = 0;
	if( GVecesProps < 3 )
	{
		GVecesProps++;
		debugf( NAME_Warning, TEXT("[PROPS] this=%08X  sizeof(ULocalPlayer)=%i  PropertiesSize=%i  FirstProperty=%08X"),
			(DWORD)(SIZE_T)this, (INT)sizeof(ULocalPlayer), GetClass()->PropertiesSize,
			(DWORD)(SIZE_T)GetClass()->PropertyLink );
		GLog->Flush();

		debugf( NAME_Warning, TEXT("[PROPS] C++: FObserverInterface en +%i  ViewState en +%i"),
			(INT)((BYTE*)(FObserverInterface*)this - (BYTE*)this),
			(INT)((BYTE*)&ViewState - (BYTE*)this) );
		GLog->Flush();

		INT Cuantas = 0;
		for( UProperty* P = GetClass()->PropertyLink; P != NULL && Cuantas < 40; P = P->PropertyLinkNext )
		{
			Cuantas++;
			debugf( NAME_Warning, TEXT("[PROPS]   +%-5i tam=%-4i %s"),
				P->Offset, P->ElementSize, *P->GetName() );
		}
		debugf( NAME_Warning, TEXT("[PROPS] total propiedades listadas: %i"), Cuantas );
		GLog->Flush();
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, y mucho: comparar `sizeof(UClase)` con
  `GetClass()->PropertiesSize` y volcar `PropertyLink` es la prueba directa de que el
  `.h` nativo casa con el `.u` del juego. Se puede poner en cualquier clase nativa
  sospechosa (cambiando `ULocalPlayer` y los miembros nombrados).
- **Estado:** QUITADA.

### [TEXCOORD]
- **Dónde va:** `FSkeletalMeshVertexBuffer` en la serialización de `FStaticLODModel`
  (rama de carga de la malla esquelética), dentro de nuestro arreglo para vértices antiguos
  de Vogster: tras mirar sin consumir el paso (stride) de la cabecera del `BulkSerialize`
  y deducir `NumTexCoords` de él.
- **Qué pregunta responde:** qué `NumTexCoords` se deduce del paso, por malla, y si cuadra.
- **Qué encontró:** el desvío de `NumTexCoords` no eran 4 bytes, era el **paso**: el vértice
  de Vogster mide 28 B más (61/68 en vez de 33/40) por `MAX_TEXCOORDS` (`docs/tarea-relevo-576.md` §16).
- **Código:**
```cpp
debugf( TEXT("[TEXCOORD] paso=%d  bUseFullPrecisionUVs=%d  ->  NumTexCoords=%d"),
	Paso, (INT)VertexBuffer.bUseFullPrecisionUVs, (INT)VertexBuffer.NumTexCoords );
```
- **¿Sirve para otro juego UE3?:** sí, para cualquier licenciatario que cambie
  `MAX_TEXCOORDS` o el formato de vértice GPU-skin: el paso de la cabecera delata el tamaño
  real del vértice sin interpretar nada más.
- **Estado:** QUITADA (sólo el `debugf`; la deducción del paso se queda).

### [PARIDAD]
- **Dónde va:** helper estático `GSondaParidad( Donde, Ar, Duenio )` llamado en
  `USkeletalMesh::Serialize` (al entrar, tras `Super`, tras `Materials`, tras `RefSkeleton`,
  antes y después de `LODModels`) y en `FStaticLODModel::Serialize` (al entrar, tras
  `Sections`, `MultiSizeIndexContainer`, `ShadowIndices` legado, `ActiveBoneIndices`,
  `Chunks`). Filtrada por el nombre de una malla, tope de 300 líneas.
- **Qué pregunta responde:** en qué bloque se desalinea el lector. Un `TArray<WORD>` empieza
  y acaba en par; si el lector acaba en impar, la desalineación viene de antes y la produjo
  una lectura de tamaño impar (un `BYTE`, un `bool`). Basta imprimir `Ar.Tell()` en cada
  frontera y buscar el primer bloque tras el que la paridad deja de cuadrar.
- **Qué encontró:** un **byte de Vogster** entre `SkeletalDepth` y `LODModels` que ningún
  árbol conoce: el contador de `LODModels` está en +3122, no en +3121. Tras el arreglo, la
  estructura decodifica limpia (`docs/tarea-relevo-576.md` §13). `tools/alinea-paridad.py`
  contrasta las líneas `[PARIDAD]` contra el paquete (`docs/index.md`).
- **Código:**
```cpp
static void GSondaParidad( const TCHAR* Donde, FArchive& Ar, UObject* Duenio )
{
	static INT GVecesParidad = 0;
	if( GVecesParidad >= 300 )
	{
		return;
	}
	if( !Duenio || appStrcmp( *Duenio->GetName(), TEXT("CH_MNPCguard01_lobby") ) != 0 )
	{
		return;
	}
	GVecesParidad++;
	debugf( TEXT("[PARIDAD] %-30s rel=%d"), Donde, (INT)Ar.Tell() );
}

// en cada frontera de bloque (Owner en FStaticLODModel, this en USkeletalMesh):
GSondaParidad( TEXT("tras Sections"), Ar, Owner );
```
- **¿Sirve para otro juego UE3?:** sí, es la más reutilizable del lote: no depende del
  formato, sólo de `Ar.Tell()`. Sirve para cualquier `Serialize` donde un licenciatario metió
  campos propios. Cambiar el filtro de nombre por el objeto que falla.
- **Estado:** QUITADA (helper, sus 12 llamadas y el comentario largo). **Se quedan**
  `GBuscandoVogster` y `GLineasChunk`, dos globales sin uso de otra sonda vieja (de chunk)
  que el propio comentario dice necesarias para enlazar objetos compilados con ella.

### [BARRERA-IDLE]
- **Dónde va:** `WxEditorFrame::OnIdle` (el latido de 20 Hz que añadimos nosotros): el
  `GEditor->Tick` y el `RedrawLevelEditingViewports` iban envueltos en una función propia con
  `__try / __except( filtro )`; el filtro registra y devuelve `EXCEPTION_CONTINUE_SEARCH`.
- **Qué pregunta responde:** si la excepción que termina el editor con `0xC000041D`
  (`STATUS_FATAL_USER_CALLBACK_EXCEPTION`, muerte sin `Critical error`) sale del tick del
  editor. Es la barrera [BARRERA] subida un nivel.
- **Qué encontró:** **nada**: «NINGUNA barrera cazo nada» sobre `Municipality_Bank_CTF`. Hay
  cuatro manejadores por encima (los tres de `Launch.cpp` + el de wxWidgets); lo que sí lo
  vio fue una sonda *vectored* en `WinMain` (`docs/plan-callback-fatal.md` §A.0b–A.0c).
- **Código:**
```cpp
static int RegistraExcepcionIdle( unsigned long Codigo, LPEXCEPTION_POINTERS Info )
{
	debugf( NAME_Log, TEXT("[BARRERA-IDLE] excepcion 0x%08X en el tick del editor"), (UINT)Codigo );
	GLog->Flush();
	if( Info != NULL && Info->ExceptionRecord != NULL )
	{
		debugf( NAME_Log, TEXT("[BARRERA-IDLE] direccion que fallo = 0x%08X"),
			(UINT)(UINT_PTR)Info->ExceptionRecord->ExceptionAddress );
		GLog->Flush();
	}
	debugf( NAME_Log, TEXT("[BARRERA-IDLE] quien llamo = 0x%08X"), (UINT)(UINT_PTR)_ReturnAddress() );
	GLog->Flush();
	return EXCEPTION_CONTINUE_SEARCH;   // no se traga nada
}

static void TickDelEditorConBarrera( DOUBLE Delta )
{
	__try
	{
		if( GEditor != NULL )
		{
			GEditor->Tick( (FLOAT)Delta );
		}
		if( GUnrealEd != NULL )
		{
			GUnrealEd->RedrawLevelEditingViewports();
		}
	}
	__except( RegistraExcepcionIdle( GetExceptionCode(), GetExceptionInformation() ) )
	{
		// Nunca se entra: el filtro devuelve CONTINUE_SEARCH.
	}
}
```
- **¿Sirve para otro juego UE3?:** con reservas. El idioma (filtro que registra y propaga,
  `__try` en función propia porque MSVC no lo admite junto a objetos con destructor) es
  correcto, pero en el editor wx no ve nada por los manejadores de encima. Para
  `0xC000041D`, empezar directamente por `AddVectoredExceptionHandler`.
- **Estado:** QUITADA. El latido (`Tick` + `RedrawLevelEditingViewports` a 20 Hz) **se
  queda**, de nuevo en línea dentro de `OnIdle`, como estaba antes de la barrera.

### [BARRERA]
- **Dónde va:** `UWindowsClient::ProcessDeferredMessages`: cada
  `Viewport->ProcessDeferredMessage( copia )` iba envuelto en una función propia con
  `__try / __except`, filtro que registra y propaga.
- **Qué pregunta responde:** la primera hipótesis sobre `0xC000041D`: que la excepción sale
  del procesamiento de mensajes diferidos (`WM_PAINT` → `Draw`), la callback que el proyecto
  había hecho alcanzable.
- **Qué encontró:** **no cazó nada** — `--- [BARRERA] en el log --- NINGUNA`; por eso se subió
  a `OnIdle` ([BARRERA-IDLE]) (`docs/plan-callback-fatal.md`).
- **Código:**
```cpp
int RegistraYPropaga(unsigned long Codigo, LPEXCEPTION_POINTERS Info)
{
	debugf( NAME_Log, TEXT("[BARRERA] excepcion 0x%08X en un mensaje diferido"), (UINT)Codigo );
	GLog->Flush();
	if( Info != NULL && Info->ExceptionRecord != NULL )
	{
		debugf( NAME_Log, TEXT("[BARRERA] direccion que fallo = 0x%08X"),
			(UINT)(UINT_PTR)Info->ExceptionRecord->ExceptionAddress );
		GLog->Flush();
	}
	debugf( NAME_Log, TEXT("[BARRERA] quien llamo = 0x%08X"),
		(UINT)(UINT_PTR)_ReturnAddress() );
	GLog->Flush();
	return EXCEPTION_CONTINUE_SEARCH;
}

static void ProcesaMensajeConBarrera( FWindowsViewport* Viewport, const FDeferredMessage& Msg )
{
	__try
	{
		Viewport->ProcessDeferredMessage( Msg );
	}
	__except( RegistraYPropaga( GetExceptionCode(), GetExceptionInformation() ) )
	{
		// Nunca se entra aqui: el filtro devuelve CONTINUE_SEARCH.
	}
}
// en el bucle: ProcesaMensajeConBarrera( DeferredMessages(MessageIndex).Viewport, DeferredMessageCopy );
```
- **¿Sirve para otro juego UE3?:** igual que [BARRERA-IDLE]: idioma correcto, sitio sin
  visibilidad en un editor wx. La dirección que registra se resuelve contra el `.map` del
  ejecutable (`tools/resuelve-direccion.py`).
- **Estado:** QUITADA. La llamada vuelve a ser la original de Epic, sin envoltorio.

### [APAGADO]
- **Dónde va:** `UEditorEngine::Send`, rama `CALLBACK_PreEngineShutdown`, justo antes de
  nuestro `GWorld = NULL` (después de `PurgePIEDataForDirtyPackagesIfNeeded`).
- **Qué pregunta responde:** que la callback llega y que `GWorld` se pone a NULL **antes**
  del purgado de `StaticExit`, para que nadie llame a `RemoveObserver()` con un `GWorld`
  liberado.
- **Qué encontró:** sale la línea y `GWorld` pasa a `00000000`
  (`[APAGADO] PreEngineShutdown: GWorld=319EB100 -> se pone a NULL`), pero la caída seguía:
  era una doble `FinishDestroy` (`docs/tarea-relevo-576.md` §32.2–32.3), resuelta luego en
  el registro nº 99.
- **Código:**
```cpp
debugf( NAME_Warning, TEXT("[APAGADO] PreEngineShutdown: GWorld=%08X -> se pone a NULL antes del purgado"),
	(DWORD)(SIZE_T)GWorld );
```
- **¿Sirve para otro juego UE3?:** poco por sí sola; es una línea de confirmación de un
  arreglo concreto. Lo reutilizable es el sitio: `CALLBACK_PreEngineShutdown` es el último
  momento antes del purgado en que todavía no se ha liberado nada.
- **Estado:** QUITADA (sólo el `debugf`). **`GWorld = NULL` y su comentario se quedan**: es
  un cambio de comportamiento, no se tocó.

### [VIEWPORT]
- **Dónde va:** `UUnrealEdEngine::RedrawLevelEditingViewports`, al principio, antes de la
  guarda `GApp && GApp->EditorFrame && …->ViewportConfigData` de la que cuelga todo el cuerpo.
  Muestreada (3 primeras + 1 de cada 100).
- **Qué pregunta responde:** si esa cadena de guardas se rompe en silencio (y entonces no se
  invalida nada) y cuántos viewports hay, con su ventana y su `FViewport`.
- **Qué encontró:** **los viewports existen y están completos**: `count=4`, los cuatro
  `enabled=1` con ventana y `FViewport` no nulos; descarta la hipótesis C.2
  (`docs/tarea-relevo-576.md` §43.1). Con el latido, `Redraw #3800` a 20 Hz
  (`docs/plan-editor-vivo.md`).
- **Código:**
```cpp
{
	static INT GVecesRedraw = 0;
	GVecesRedraw++;
	if( GVecesRedraw <= 3 || (GVecesRedraw % 100) == 0 )
	{
		const UBOOL bApp   = GApp ? TRUE : FALSE;
		const UBOOL bFrame = (GApp && GApp->EditorFrame) ? TRUE : FALSE;
		const UBOOL bDatos = (GApp && GApp->EditorFrame && GApp->EditorFrame->ViewportConfigData) ? TRUE : FALSE;
		debugf( NAME_Warning, TEXT("[VIEWPORT] Redraw #%i  GApp=%i EditorFrame=%i ViewportConfigData=%i"),
			GVecesRedraw, bApp?1:0, bFrame?1:0, bDatos?1:0 );
		GLog->Flush();
		if( bDatos )
		{
			const INT Cuenta = GApp->EditorFrame->ViewportConfigData->GetViewportCount();
			debugf( NAME_Warning, TEXT("[VIEWPORT]   count=%i"), Cuenta );
			GLog->Flush();
			for( INT vi = 0; vi < Cuenta; vi++ )
			{
				FVCD_Viewport& V = GApp->EditorFrame->ViewportConfigData->AccessViewport(vi);
				debugf( NAME_Warning, TEXT("[VIEWPORT]   [%i] enabled=%i  ventana=%08X  viewport=%08X"),
					vi, V.bEnabled?1:0, (DWORD)(SIZE_T)V.ViewportWindow,
					(V.ViewportWindow && V.ViewportWindow->Viewport) ? (DWORD)(SIZE_T)V.ViewportWindow->Viewport : 0 );
			}
			GLog->Flush();
		}
	}
}
```
- **¿Sirve para otro juego UE3?:** sí, para cualquier editor UE3 con el viewport negro: dice
  en una línea si el problema está antes (no hay viewports / la guarda falla) o después
  (hay viewports y no se dibujan → [DRAW]).
- **Estado:** QUITADA.
