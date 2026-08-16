"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { exampleExpiredMission } from "@/lib/mock-data/missions";
import { MissionRecord } from "@/types/mission";

const STORAGE_KEY = "treasure-hunter-mission-journal-v1";

export function useMissionJournal() {
  const [records, setRecords] = useState<MissionRecord[]>([exampleExpiredMission]);
  const [hydrated, setHydrated] = useState(false);
  useEffect(() => {
    const stored = window.localStorage.getItem(STORAGE_KEY);
    if (stored) {
      try { setRecords(JSON.parse(stored) as MissionRecord[]); } catch { /* retain safe demo record */ }
    }
    setHydrated(true);
  }, []);
  useEffect(() => {
    if (hydrated) window.localStorage.setItem(STORAGE_KEY, JSON.stringify(records));
  }, [hydrated, records]);
  const saveRecord = useCallback((record: MissionRecord) => {
    setRecords((current) => [record, ...current.filter((item) => item.id !== record.id)]);
  }, []);
  const progress = useMemo(() => {
    const investigated = records.filter((record) => record.stance).length;
    const reviews = records.filter((record) => record.laterObservation).length;
    const rationales = records.filter((record) => record.reasoning?.length).length;
    const xp = investigated * 80 + rationales * 35 + reviews * 45;
    return { level: Math.max(1, Math.floor(xp / 250) + 1), xp, investigated, reviews, rationales };
  }, [records]);
  return { records, saveRecord, progress };
}
