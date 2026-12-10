using UnityEngine;

namespace LineaDeRuptura.Missions
{
    public enum MissionId : byte
    {
        Mission01_AbrirPaso = 0,
        Mission02_AvenidaCortada = 1,
        Mission03_LineaSubterranea = 2,
        Mission04_ViaductoRoto = 3,
        Mission05_NucleoLaboratorio = 4
    }

    public sealed class MissionDefinition
    {
        public readonly MissionId Id;
        public readonly int Order;
        public readonly string Code;
        public readonly string Title;
        public readonly string SectorHeader;
        public readonly string LobbyHeader;
        public readonly string RouteDescription;
        public readonly string ShortSummary;
        public readonly string DefaultRoomCode;
        public readonly string SceneName;
        public readonly string ScenePath;
        public readonly bool Playable;
        public readonly string IntroTitle;
        public readonly string IntroLine1;
        public readonly string IntroLine2;
        public readonly double IntroCue2Time;
        public readonly string OutroTitle;
        public readonly string OutroLine;
        public readonly string SuccessDetail;

        public MissionDefinition(
            MissionId id, int order, string code, string title, string sectorHeader, string lobbyHeader,
            string routeDescription, string shortSummary, string defaultRoomCode, string sceneName,
            bool playable, string introTitle, string introLine1, string introLine2, double introCue2Time,
            string outroTitle, string outroLine, string successDetail)
        {
            Id = id;
            Order = order;
            Code = code;
            Title = title;
            SectorHeader = sectorHeader;
            LobbyHeader = lobbyHeader;
            RouteDescription = routeDescription;
            ShortSummary = shortSummary;
            DefaultRoomCode = defaultRoomCode;
            SceneName = sceneName;
            ScenePath = "Assets/_Project/Scenes/" + sceneName + ".unity";
            Playable = playable;
            IntroTitle = introTitle;
            IntroLine1 = introLine1;
            IntroLine2 = introLine2;
            IntroCue2Time = introCue2Time;
            OutroTitle = outroTitle;
            OutroLine = outroLine;
            SuccessDetail = successDetail;
        }
    }

    public static class MissionCatalog
    {
        private static readonly MissionDefinition[] Entries =
        {
            new MissionDefinition(
                MissionId.Mission01_AbrirPaso,
                1,
                "01",
                "Abrir paso",
                "NIVEL 01  /  SECTOR INDUSTRIAL",
                "NIVEL 1  /  ABRIR PASO",
                "Cruza el acceso industrial, restablece las bombas de la galería y alcanza la evacuación por el patio de carga.",
                "Avanza hasta la galería, arranca las bombas y sella la salida de despacho.",
                "AbrirPaso",
                "Mission01",
                true,
                "ABRIR PASO",
                "Inserción abortada por tormenta. El helicóptero no puede sostener posición sobre el distrito.",
                "Crucen el complejo industrial hacia la avenida y bajen al metro.\nBusca el panel para abrir la compuerta de acceso.",
                4.6,
                "MISIÓN COMPLETADA",
                "La persiana selló el corredor. Adelante se abre la avenida hacia el metro.",
                "Has sellado la salida industrial hacia la avenida."
            ),
            new MissionDefinition(
                MissionId.Mission02_AvenidaCortada,
                2,
                "02",
                "Avenida cortada",
                "NIVEL 02  /  DISTRITO URBANO",
                "NIVEL 2  /  AVENIDA CORTADA",
                "Avanza a pie por la avenida bloqueada bajo la tormenta, rodea el corte por el pasaje comercial y abre la verja de la boca del metro.",
                "Supera el bloqueo vehicular, cruza el pasaje lateral y defiende la plaza del metro.",
                "AvenidaCortada",
                "Mission02",
                true,
                "AVENIDA CORTADA",
                "Sin apoyo aéreo ni transporte. La ruta al laboratorio sigue a pie por el distrito en cuarentena.",
                "Atraviesen la avenida bloqueada y desvíense por el pasaje lateral hacia la boca del metro.",
                4.5,
                "ACCESO AL METRO ASEGURADO",
                "La verja subterránea selló la entrada. El descenso hacia la línea norte está despejado.",
                "Has asegurado la boca del metro rumbo al siguiente sector."
            ),
            new MissionDefinition(
                MissionId.Mission03_LineaSubterranea,
                3,
                "03",
                "Línea subterránea",
                "NIVEL 03  /  RED DE METRO",
                "NIVEL 3  /  LÍNEA SUBTERRÁNEA",
                "Desciende por el vestíbulo de la Línea Norte, restablece la tracción en la subestación subterránea y evacúa en el tren del andén principal.",
                "Fuerza la compuerta del vestíbulo, energiza las vías y aborda el tren de evacuación.",
                "LineaSubterranea",
                "Mission03",
                true,
                "LÍNEA SUBTERRÁNEA",
                "La persiana de superficie quedó sellada atrás. Bajo la avenida, la red de metro de la Línea Norte sigue intacta.",
                "Crucen el vestíbulo, devuelvan la tracción a las vías y pongan en marcha el tren del andén principal.",
                4.5,
                "TREN EN MARCHA",
                "Las puertas cerraron y el tren acelera por el túnel norte hacia un destino aún incierto.",
                "Has puesto en marcha el tren de evacuación a través de la red subterránea."
            ),
            new MissionDefinition(
                MissionId.Mission04_ViaductoRoto,
                4,
                "04",
                "Viaducto roto",
                "NIVEL 04  /  VIADUCTO NORTE",
                "NIVEL 4  /  VIADUCTO ROTO",
                "Desembarca del tren ante el viaducto colapsado, opera la torre de señalización y baja el puente basculante al laboratorio.",
                "Cruza el andén del viaducto, opera la torre de dos niveles y baja el puente hacia el laboratorio.",
                "ViaductoRoto",
                "Mission04",
                true,
                "VIADUCTO ROTO",
                "El tren emergió del túnel norte y frenó de golpe ante el tramo colapsado bajo la niebla del amanecer.",
                "Crucen el andén hacia la torre de señalización y bajen el puente basculante para alcanzar la esclusa del laboratorio.",
                4.5,
                "ESCLUSA DEL LABORATORIO SELLADA",
                "La compuerta blindada cerró tras el escuadrón. El acceso al interior del laboratorio queda asegurado.",
                "Has cruzado el viaducto y sellado la esclusa exterior del laboratorio."
            ),
            new MissionDefinition(
                MissionId.Mission05_NucleoLaboratorio,
                5,
                "05",
                "Núcleo del laboratorio",
                "NIVEL 05  /  LABORATORIO NORTE",
                "NIVEL 5  /  NÚCLEO DEL LABORATORIO",
                "Cruza el ala de triaje y la galería de cultivo de dos niveles, purga el núcleo y resiste en la azotea hasta la extracción aérea.",
                "Atraviesa el laboratorio invadido, purga el núcleo y alcanza el helicóptero en la azotea.",
                "NucleoLab",
                "Mission05",
                true,
                "NÚCLEO DEL LABORATORIO",
                "Esclusa interior descontaminada. Más allá del ala de triaje, los cultivos de biocontención cedieron ante el brote.",
                "Crucen el laboratorio, purguen el núcleo de contención y suban a la azotea para la extracción aérea.",
                4.5,
                "EXTRACCIÓN COMPLETADA",
                "El helicóptero despega sobre el cañón con el escuadrón y los datos de contención a salvo.",
                "Has completado la campaña y escapado del Laboratorio Norte por vía aérea."
            )
        };

        public static int Count => Entries.Length;

        public static string TacticalTip(MissionId mission) => mission switch
        {
            MissionId.Mission01_AbrirPaso => "Activa las bombas desde cobertura. Guarda munición para defender el patio.",
            MissionId.Mission02_AvenidaCortada => "Cruza entre vehículos y reserva una granada para la defensa del metro.",
            MissionId.Mission03_LineaSubterranea => "Recarga antes de bajar al andén. Mantén abierta la ruta de regreso a tu equipo.",
            MissionId.Mission04_ViaductoRoto => "Reparte la defensa de las escaleras. Cruza cuando la barrera del puente se retire.",
            MissionId.Mission05_NucleoLaboratorio => "Reserva un botiquín para la azotea y protege el acceso al helipuerto.",
            _ => ""
        };

        public static MissionDefinition Get(MissionId id)
        {
            int index = (int)id;
            if (index >= 0 && index < Entries.Length) return Entries[index];
            return Entries[0];
        }

        public static MissionDefinition GetAt(int index)
        {
            if (index >= 0 && index < Entries.Length) return Entries[index];
            return Entries[0];
        }

        public static bool TryGetNextPlayable(MissionId current, out MissionId next)
        {
            for (int i = (int)current + 1; i < Entries.Length; i++)
            {
                if (Entries[i].Playable && IsSceneAvailable(Entries[i].Id))
                {
                    next = Entries[i].Id;
                    return true;
                }
            }
            next = current;
            return false;
        }

        public static MissionId ParseOrDefault(string raw)
        {
            if (string.IsNullOrWhiteSpace(raw)) return MissionId.Mission01_AbrirPaso;
            string cleaned = raw.Trim().ToLowerInvariant();
            if (cleaned == "1" || cleaned == "mission02" || cleaned == "avenida" || cleaned == "avenidacortada")
                return MissionId.Mission02_AvenidaCortada;
            if (cleaned == "2" || cleaned == "mission03" || cleaned == "metro" || cleaned == "lineasubterranea" || cleaned == "subterranea")
                return MissionId.Mission03_LineaSubterranea;
            if (cleaned == "3" || cleaned == "mission04" || cleaned == "viaducto" || cleaned == "viaductoroto" || cleaned == "puente")
                return MissionId.Mission04_ViaductoRoto;
            if (cleaned == "4" || cleaned == "mission05" || cleaned == "lab" || cleaned == "laboratorio" || cleaned == "nucleo" || cleaned == "nucleolaboratorio")
                return MissionId.Mission05_NucleoLaboratorio;
            return MissionId.Mission01_AbrirPaso;
        }

        public static string InteractionLabel(MissionId id, MissionStage stage)
        {
            if (id == MissionId.Mission05_NucleoLaboratorio)
            {
                return stage switch
                {
                    MissionStage.Advance => "Abrir la compuerta hacia la galería de cultivo",
                    MissionStage.PowerA => "Descargar datos de biocontención (Pasarela +3.6 m)",
                    MissionStage.PowerB => "Activar la purga del núcleo y desbloquear la azotea",
                    MissionStage.Yard => "Transmitir señal de extracción al helicóptero",
                    _ => null
                };
            }

            if (id == MissionId.Mission04_ViaductoRoto)
            {
                return stage switch
                {
                    MissionStage.Advance => "Abrir el portón hacia la torre de señalización",
                    MissionStage.PowerA => "Activar el relé hidráulico superior",
                    MissionStage.PowerB => "Arrancar la bomba de contrapesos",
                    MissionStage.Yard => "Iniciar el descenso del puente basculante",
                    _ => null
                };
            }

            if (id == MissionId.Mission03_LineaSubterranea)
            {
                return stage switch
                {
                    MissionStage.Advance => "Forzar la compuerta del corredor técnico",
                    MissionStage.PowerA => "Activar los fusibles de tracción",
                    MissionStage.PowerB => "Restablecer energía del tercer riel",
                    MissionStage.Yard => "Activar la consola del tren de evacuación",
                    _ => null
                };
            }

            if (id == MissionId.Mission02_AvenidaCortada)
            {
                return stage switch
                {
                    MissionStage.Advance => "Abrir el paso al pasaje comercial",
                    MissionStage.PowerA => "Cortar la alarma de la subestación",
                    MissionStage.PowerB => "Restablecer energía de la salida",
                    MissionStage.Yard => "Accionar la verja de la boca del metro",
                    _ => null
                };
            }

            return stage switch
            {
                MissionStage.Advance => "Activar la compuerta",
                MissionStage.PowerA => "Restablecer la bomba A",
                MissionStage.PowerB => "Arrancar la bomba B",
                MissionStage.Yard => "Abrir la salida de carga",
                _ => null
            };
        }

        public static string ObjectiveText(MissionId id, MissionStage stage, string countdown)
        {
            if (id == MissionId.Mission05_NucleoLaboratorio)
            {
                return stage switch
                {
                    MissionStage.Hold => "01 / TRIAJE · Resiste mientras abre la compuerta de biocontención" + countdown,
                    MissionStage.Exit => "01 / TRIAJE · Entra a la galería de cultivo",
                    MissionStage.PowerA => "02 / CULTIVO · Sube a la pasarela y descarga los datos de contención A",
                    MissionStage.PowerB => "02 / CULTIVO · Baja al núcleo central y activa la purga B",
                    MissionStage.PumpHold => "02 / NÚCLEO · Resiste durante la purga hasta liberar la azotea" + countdown,
                    MissionStage.Yard => "03 / AZOTEA · Sube a la cubierta y transmite la baliza de extracción",
                    MissionStage.ExtractionHold => "03 / HELIPUERTO · Defiende la azotea mientras aterriza el helicóptero" + countdown,
                    MissionStage.Evacuate => "03 / HELIPUERTO · Helicóptero en pista — cruza al punto de embarque",
                    MissionStage.SealExit => "03 / HELIPUERTO · Sellando compuerta de pista — despeja el helipuerto",
                    MissionStage.Success => "Extracción aérea completada",
                    MissionStage.Failure => "Misión fallida",
                    _ => "01 / TRIAJE · Cruza la esclusa y activa la compuerta del ala clínica"
                };
            }

            if (id == MissionId.Mission04_ViaductoRoto)
            {
                return stage switch
                {
                    MissionStage.Hold => "01 / VIADUCTO · Resiste mientras abre el paso a la torre" + countdown,
                    MissionStage.Exit => "01 / VIADUCTO · Cruza hacia el patio de señalización",
                    MissionStage.PowerA => "02 / TORRE · Sube a la pasarela y activa el relé hidráulico A",
                    MissionStage.PowerB => "02 / TORRE · Baja a la sala de contrapesos y arranca la bomba B",
                    MissionStage.PumpHold => "02 / TORRE · Defiende la torre mientras libera la cabecera norte" + countdown,
                    MissionStage.Yard => "03 / PUENTE · Activa la consola hidráulica del puente basculante",
                    MissionStage.ExtractionHold => "03 / PUENTE · Resiste mientras desciende el puente basculante" + countdown,
                    MissionStage.Evacuate => "03 / LABORATORIO · Puente encajado — cruza a la esclusa blindada",
                    MissionStage.SealExit => "03 / LABORATORIO · Sellando compuerta blindada — despeja la esclusa",
                    MissionStage.Success => "Esclusa del laboratorio sellada",
                    MissionStage.Failure => "Misión fallida",
                    _ => "01 / VIADUCTO · Avanza por el andén y activa el paso a la torre"
                };
            }

            if (id == MissionId.Mission03_LineaSubterranea)
            {
                return stage switch
                {
                    MissionStage.Hold => "01 / VESTÍBULO · Resiste mientras abre la compuerta de seguridad" + countdown,
                    MissionStage.Exit => "01 / VESTÍBULO · Entra al corredor técnico",
                    MissionStage.PowerA => "02 / SUBESTACIÓN · Activa los fusibles de tracción (subestación sur)",
                    MissionStage.PowerB => "02 / SUBESTACIÓN · Restablece el tercer riel (sala técnica norte)",
                    MissionStage.PumpHold => "02 / SUBESTACIÓN · Resiste mientras sube la energía al andén" + countdown,
                    MissionStage.Yard => "03 / ANDÉN NORTE · Activa la consola del tren de evacuación",
                    MissionStage.ExtractionHold => "03 / ANDÉN NORTE · Defiende el andén mientras energiza el tren" + countdown,
                    MissionStage.Evacuate => "03 / ANDÉN NORTE · Puertas del tren abiertas — aborda el vagón",
                    MissionStage.SealExit => "03 / ANDÉN NORTE · Cerrando puertas del tren — despeja el vagón",
                    MissionStage.Success => "Tren de evacuación en marcha",
                    MissionStage.Failure => "Misión fallida",
                    _ => "01 / VESTÍBULO · Avanza por la taquilla y activa la compuerta técnica"
                };
            }

            if (id == MissionId.Mission02_AvenidaCortada)
            {
                return stage switch
                {
                    MissionStage.Hold => "01 / AVENIDA · Resiste mientras despeja el paso al pasaje" + countdown,
                    MissionStage.Exit => "01 / AVENIDA · Entra al pasaje comercial",
                    MissionStage.PowerA => "02 / PASAJE · Corta la alarma en la subestación",
                    MissionStage.PowerB => "02 / PASAJE · Restablece energía hacia la plaza del metro",
                    MissionStage.PumpHold => "02 / PASAJE · Defiende el pasaje mientras abre la persiana" + countdown,
                    MissionStage.Yard => "03 / PLAZA METRO · Llega al control de la boca del metro",
                    MissionStage.ExtractionHold => "03 / PLAZA METRO · Defiende la entrada del metro" + countdown,
                    MissionStage.Evacuate => "03 / PLAZA METRO · Desciende a la estación del metro",
                    MissionStage.SealExit => "03 / PLAZA METRO · Asegura la verja y despeja el acceso",
                    MissionStage.Success => "Acceso al metro asegurado",
                    MissionStage.Failure => "Misión fallida",
                    _ => "01 / AVENIDA · Avanza por el bloqueo y activa el desvío"
                };
            }

            return stage switch
            {
                MissionStage.Hold => "01 / ACCESO · Resiste mientras abre la compuerta" + countdown,
                MissionStage.Exit => "01 / ACCESO · Cruza al corredor de servicio",
                MissionStage.PowerA => "02 / GALERÍA · Restablece la bomba A",
                MissionStage.PowerB => "02 / GALERÍA · Arranca la bomba B",
                MissionStage.PumpHold => "02 / GALERÍA · Defiende la sala de bombas" + countdown,
                MissionStage.Yard => "03 / PATIO · Llega al control de salida",
                MissionStage.ExtractionHold => "03 / PATIO · Resiste hasta abrir la salida" + countdown,
                MissionStage.Evacuate => "03 / PATIO · Cruza al punto de evacuación",
                MissionStage.SealExit => "03 / PATIO · Asegura la salida y despeja el corredor",
                MissionStage.Success => "Evacuación completada",
                MissionStage.Failure => "Misión fallida",
                _ => "01 / ACCESO · Avanza y activa el mecanismo"
            };
        }

        public static bool IsSceneAvailable(MissionId id)
        {
            var def = Get(id);
            return def.Playable && Application.CanStreamedLevelBeLoaded(def.SceneName);
        }
    }
}
