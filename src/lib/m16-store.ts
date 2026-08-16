"use client";

import { useEffect, useMemo, useState } from "react";
import { adaptScenarioSnapshots, deriveNotification, M16_NOTIFICATION_STORAGE_KEY, M16_SNAPSHOT_STORAGE_KEY, retainNotification } from "./m16-delivery";
import { suppliedM15Snapshots } from "./mock-data/m15-snapshots";
import { M16NotificationRecord, SuppliedM15Snapshot } from "../types/m16-delivery";

const UPDATE_EVENT = "treasure-hunter-m16-storage-updated";

function readArray<T>(key: string): T[] {
  try { const value = window.localStorage.getItem(key); return value ? JSON.parse(value) as T[] : []; }
  catch { return []; }
}

export function useM16Delivery() {
  const presentations = useMemo(() => adaptScenarioSnapshots(suppliedM15Snapshots), []);
  const [notifications, setNotifications] = useState<M16NotificationRecord[]>([]);
  const [hydrated, setHydrated] = useState(false);
  useEffect(() => {
    const synchronize = () => setNotifications(readArray<M16NotificationRecord>(M16_NOTIFICATION_STORAGE_KEY));
    const previous = readArray<SuppliedM15Snapshot>(M16_SNAPSHOT_STORAGE_KEY);
    let records = readArray<M16NotificationRecord>(M16_NOTIFICATION_STORAGE_KEY);
    for (const current of suppliedM15Snapshots) {
      const prior = previous.find((snapshot) => snapshot.scenario === current.scenario);
      if (prior) records = retainNotification(records, deriveNotification(prior, current));
    }
    window.localStorage.setItem(M16_NOTIFICATION_STORAGE_KEY, JSON.stringify(records));
    window.localStorage.setItem(M16_SNAPSHOT_STORAGE_KEY, JSON.stringify(suppliedM15Snapshots));
    setNotifications(records); setHydrated(true);
    window.addEventListener(UPDATE_EVENT, synchronize); window.addEventListener("storage", synchronize);
    window.dispatchEvent(new Event(UPDATE_EVENT));
    return () => { window.removeEventListener(UPDATE_EVENT, synchronize); window.removeEventListener("storage", synchronize); };
  }, []);
  return { presentations, notifications, hydrated };
}

