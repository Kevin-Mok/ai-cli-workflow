export type TocHeading = {
   id: string;
   text: string;
   level: number;
};

export function pickActiveHeading(items: { id: string; top: number }[], y: number): string | null {
   const first = items[0];
   if (!first) return null;

   let active = first.id;
   for (const item of items) {
      if (item.top <= y) active = item.id;
      else break;
   }
   return active;
}

export function extractTocHeadings(root: ParentNode): TocHeading[] {
   const headings: TocHeading[] = [];
   const nodes = root.querySelectorAll("h1,h2,h3,h4,h5,h6");

   for (const node of Array.from(nodes)) {
      const id = node.id || node.querySelector("[id]")?.id;
      if (!id) continue;

      const clone = node.cloneNode(true) as HTMLElement;
      clone.querySelectorAll(".anchor").forEach((anchor) => anchor.remove());
      const text = clone.innerText.replace(/\s+/g, " ").trim();
      if (!text) continue;

      headings.push({ id, text, level: Number(node.tagName.slice(1)) });
   }

   return headings;
}

export function sameTocHeadings(a: TocHeading[], b: TocHeading[]): boolean {
   if (a.length !== b.length) return false;
   return a.every((heading, i) => {
      const other = b.at(i);
      return (
         other !== undefined &&
         heading.id === other.id &&
         heading.text === other.text &&
         heading.level === other.level
      );
   });
}

export function headingIndent(level: number): number {
   return Math.max(0, level - 1) * 10;
}
