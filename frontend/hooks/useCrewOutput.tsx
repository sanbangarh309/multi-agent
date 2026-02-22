"use client";

import axios from "axios";
import { useEffect, useState } from "react";
import toast from "react-hot-toast";

export type EventType = {
  data: string;
  timestamp: string;
};

export type NamedUrl = {
  name: string;
  url: string;
};

export type BusinessareaInfo = {
  technology: string;
  businessarea: string;
  blog_articles_urls: string[];
  youtube_interview_urls: NamedUrl[];
};

export const useCrewOutput = () => {
  // State
  const [running, setRunning] = useState<boolean>(false);
  const [technologies, setTechnologies] = useState<string[]>([]);
  const [businessareas, setBusinessareas] = useState<string[]>([]);
  const [events, setEvents] = useState<EventType[]>([]);
  const [businessareaInfoList, setBusinessareaInfoList] = useState<BusinessareaInfo[]>([]);
  const [currentInputId, setCurrentInputId] = useState<string>("");

  // useEffects
  useEffect(() => {
    if (!currentInputId || !running) return;

    let stopped = false;
    let intervalId: NodeJS.Timeout | null = null;

    const fetchOutputStatus = async () => {
      try {
        const response = await axios.get<{
          status: string;
          result: { businessareas: BusinessareaInfo[] } | null;
          events: EventType[];
        }>(`http://localhost:3001/api/multiagent/${currentInputId}`);

        const { status, events: fetchedEvents, result } = response.data;

        setEvents(fetchedEvents || []);

        if (result?.businessareas) {
          setBusinessareaInfoList(result.businessareas);
        }

        if (status === "COMPLETE" || status === "ERROR") {
          if (intervalId) clearInterval(intervalId);
          if (!stopped) {
            setRunning(false);
            toast.success(`Output ${status.toLowerCase()}.`);
          }
        }
      } catch (error) {
        if (intervalId) clearInterval(intervalId);
        if (!stopped) {
          setRunning(false);
          toast.error("Failed to get output status.");
        }
        console.error(error);
      }
    };

    // 🔁 Poll every 5 seconds (much lighter)
    intervalId = setInterval(fetchOutputStatus, 5000);

    // 🔥 Fetch once immediately
    fetchOutputStatus();

    return () => {
      stopped = true;
      if (intervalId) clearInterval(intervalId);
    };
  }, [currentInputId, running]);

  const startOutput = async () => {
    if (running) return;

    setEvents([]);
    setBusinessareaInfoList([]);
    setRunning(true);

    try {
      const response = await axios.post<{ input_id: string }>(
        "http://localhost:3001/api/multiagent",
        {
          technologies,
          businessareas,
        }
      );

      toast.success("Output started");
      setCurrentInputId(response.data.input_id);
    } catch (error) {
      toast.error("Failed to start output");
      setRunning(false);
      setCurrentInputId("");
      console.error(error);
    }
  };

  return {
    running,
    events,
    setEvents,
    businessareaInfoList,
    setBusinessareaInfoList,
    currentInputId,
    setCurrentInputId,
    technologies,
    setTechnologies,
    businessareas,
    setBusinessareas,
    startOutput,
  };
};