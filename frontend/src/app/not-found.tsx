import React from "react";
import Link from "next/link";
import { FileQuestion } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function NotFound(): React.JSX.Element {
  return (
    <div className="mx-auto max-w-xl py-16">
      <Card>
        <CardHeader className="items-center text-center">
          <div className="mb-2 flex h-11 w-11 items-center justify-center rounded-lg border border-slate-200 bg-slate-100 text-slate-600">
            <FileQuestion className="h-5 w-5" aria-hidden="true" />
          </div>
          <CardTitle className="text-xl">404 — Page Not Found</CardTitle>
          <CardDescription>
            The page or project showcase you requested does not exist or is not publicly available.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap justify-center gap-3">
          <Button asChild>
            <Link href="/">Browse Public Showcase</Link>
          </Button>
          <Button variant="secondary" asChild>
            <Link href="/student">Go to Student Portal</Link>
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
