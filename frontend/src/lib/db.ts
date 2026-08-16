import { openDB, DBSchema } from "idb";

interface FasalRakshakDB extends DBSchema {
  "offline-reports": {
    key: string;
    value: {
      id: string;
      crop_type: string;
      incident_type: string;
      village: string;
      district: string;
      state: string;
      lat: number;
      lng: number;
      incident_time: string;
      description: string;
      file_buffer: ArrayBuffer;
      file_type: string;
      timestamp: number;
    };
  };
}

const DB_NAME = "FasalRakshakDB";
const STORE_NAME = "offline-reports";

export async function initDB() {
  return openDB<FasalRakshakDB>(DB_NAME, 1, {
    upgrade(db) {
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        db.createObjectStore(STORE_NAME, { keyPath: "id" });
      }
    },
  });
}

export async function saveOfflineReport(report: any) {
  const db = await initDB();
  await db.put(STORE_NAME, report);
}

export async function getOfflineReports() {
  const db = await initDB();
  return db.getAll(STORE_NAME);
}

export async function removeOfflineReport(id: string) {
  const db = await initDB();
  await db.delete(STORE_NAME, id);
}
