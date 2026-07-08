import { Lightbulb, CheckCircle2, AlertTriangle } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { ReflectionNote } from "@/types/agent";

interface ReflectionPanelProps {
  assumptions: string[];
  notes: ReflectionNote[];
}

export function ReflectionPanel({ assumptions, notes }: ReflectionPanelProps) {
  const insertedNotes = notes.filter((n) => n.inserted_task_title);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Lightbulb size={14} className="text-accent" />
          Reflection &amp; assumptions
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-5">
        <div>
          <p className="mb-2 text-[11px] font-medium uppercase tracking-wide text-muted dark:text-muted-dark">
            Assumptions made
          </p>
          {assumptions.length === 0 ? (
            <p className="text-xs text-muted dark:text-muted-dark">None — the request was fully specified.</p>
          ) : (
            <ul className="space-y-1.5">
              {assumptions.map((a, i) => (
                <li key={i} className="flex items-start gap-2 text-[12.5px] leading-snug">
                  <span className="mt-1 h-1 w-1 shrink-0 rounded-full bg-accent" />
                  {a}
                </li>
              ))}
            </ul>
          )}
        </div>

        <div>
          <p className="mb-2 text-[11px] font-medium uppercase tracking-wide text-muted dark:text-muted-dark">
            Self-check
          </p>
          {notes.length === 0 ? (
            <p className="text-xs text-muted dark:text-muted-dark">No reflection notes yet.</p>
          ) : (
            <ul className="space-y-2">
              {notes.map((note, i) => (
                <li key={i} className="rounded-lg border border-border p-2.5 dark:border-border-dark">
                  <div className="flex items-center gap-2">
                    {note.is_sufficient ? (
                      <CheckCircle2 size={13} className="text-status-completed" />
                    ) : (
                      <AlertTriangle size={13} className="text-status-running" />
                    )}
                    <span className="text-[12.5px] font-medium">{note.task_title}</span>
                  </div>
                  {note.missing_points.length > 0 && (
                    <ul className="ml-5 mt-1 list-disc space-y-0.5 text-[11.5px] text-muted dark:text-muted-dark">
                      {note.missing_points.map((point, j) => (
                        <li key={j}>{point}</li>
                      ))}
                    </ul>
                  )}
                  {note.raw_notes && (
                    <p className="mt-1 text-[11.5px] text-muted dark:text-muted-dark">{note.raw_notes}</p>
                  )}
                </li>
              ))}
            </ul>
          )}
        </div>

        {insertedNotes.length > 0 && (
          <div>
            <p className="mb-2 text-[11px] font-medium uppercase tracking-wide text-muted dark:text-muted-dark">
              Inserted tasks
            </p>
            <div className="flex flex-wrap gap-1.5">
              {insertedNotes.map((n, i) => (
                <Badge key={i} variant="inserted">
                  {n.inserted_task_title}
                </Badge>
              ))}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
