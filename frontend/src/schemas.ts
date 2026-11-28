import { z } from "zod";
export const WBRRespSchema = z.object({ city: z.string(), weather_source: z.string(), digest: z.string(), status: z.enum(["GREEN_WBR", "AMBER_FILL_DROP", "RED_CANCEL_SPIKE"]), latency_ms: z.number() });
