"use client";

import { startTransition, useDeferredValue, useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { searchLocations } from "@/lib/api";
import { sampleSearch } from "@/lib/sample-data";
import type { Hazard, SearchResult } from "@/lib/types";

interface LocationSearchProps {
  hazard: Hazard;
}

export function LocationSearch({ hazard }: LocationSearchProps) {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>(sampleSearch.items.slice(0, 5));
  const deferredQuery = useDeferredValue(query);
  const visibleResults = deferredQuery.trim()
    ? results
    : sampleSearch.items.slice(0, 5);

  useEffect(() => {
    let active = true;

    if (!deferredQuery.trim()) {
      return () => {
        active = false;
      };
    }

    startTransition(() => {
      void searchLocations(deferredQuery).then((payload) => {
        if (active) {
          setResults(payload.items.slice(0, 6));
        }
      });
    });

    return () => {
      active = false;
    };
  }, [deferredQuery]);

  return (
    <div className="search-shell">
      <label htmlFor="location-search" className="eyebrow">
        Jump to a location
      </label>
      <input
        id="location-search"
        className="search-input"
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder="Search London, Tokyo, Delhi..."
      />
      <div className="search-results">
        {visibleResults.map((result) => (
          <button
            type="button"
            key={result.slug}
            className="search-result"
            onClick={() => router.push(`/location/${result.slug}?hazard=${hazard}`)}
          >
            <span>{result.name}</span>
            <span>{result.country}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
