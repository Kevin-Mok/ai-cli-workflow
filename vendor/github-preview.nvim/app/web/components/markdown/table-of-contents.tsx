import { useEffect, useState } from "react";
import { cn } from "../../utils.ts";
import { IconButton } from "../icon-button.tsx";
import { PanelCloseIcon } from "../icons/panel-close.tsx";
import { PanelOpenIcon } from "../icons/panel-open.tsx";
import { headingIndent, pickActiveHeading, type TocHeading } from "./toc.ts";

type Props = {
   headings: TocHeading[];
   markdownElement: HTMLElement;
   markdownContainerElement: HTMLElement;
   isCollapsed: boolean;
   setIsCollapsed: (collapsed: boolean) => void;
};

const HEADING_SELECTOR = "h1,h2,h3,h4,h5,h6";

function headingElement(markdownElement: HTMLElement, id: string): Element | null {
   const anchor = markdownElement.querySelector(`[id="${CSS.escape(id)}"]`);
   if (!anchor) return null;
   return anchor.closest(HEADING_SELECTOR) ?? anchor;
}

export const TableOfContents = ({
   headings,
   markdownElement,
   markdownContainerElement,
   isCollapsed,
   setIsCollapsed,
}: Props) => {
   const [activeId, setActiveId] = useState<string | null>(null);

   useEffect(() => {
      let frameId: number | null = null;

      const update = () => {
         const containerTop = markdownContainerElement.getBoundingClientRect().top;
         const items = headings.flatMap((heading) => {
            const element = headingElement(markdownElement, heading.id);
            if (!element) return [];
            const rect = element.getBoundingClientRect();
            return [
               {
                  id: heading.id,
                  top: rect.top - containerTop + markdownContainerElement.scrollTop,
               },
            ];
         });
         setActiveId(pickActiveHeading(items, markdownContainerElement.scrollTop + 80));
      };

      const onScroll = () => {
         if (frameId !== null) return;
         frameId = requestAnimationFrame(() => {
            frameId = null;
            update();
         });
      };

      update();
      markdownContainerElement.addEventListener("scroll", onScroll, { passive: true });
      return () => {
         markdownContainerElement.removeEventListener("scroll", onScroll);
         if (frameId !== null) cancelAnimationFrame(frameId);
      };
   }, [headings, markdownElement, markdownContainerElement]);

   const scrollToHeading = (id: string) => {
      const element = headingElement(markdownElement, id);
      if (!element) return;

      const containerRect = markdownContainerElement.getBoundingClientRect();
      const headingRect = element.getBoundingClientRect();
      const top = markdownContainerElement.scrollTop + headingRect.top - containerRect.top - 56;
      markdownContainerElement.scrollTo({ top: Math.max(0, top), behavior: "smooth" });
      setActiveId(id);
   };

   return (
      <aside
         aria-label="Table of contents"
         className={cn(
            "mr-2 flex h-full min-h-0 shrink-0 flex-col overflow-hidden rounded-md border",
            "border-github-border-default bg-github-canvas-default",
            isCollapsed ? "w-12" : "w-64",
         )}
      >
         <div
            className={cn(
               "flex h-[40px] shrink-0 items-center border-b border-github-border-default bg-github-canvas-subtle",
               isCollapsed ? "justify-center" : "justify-between px-3",
            )}
         >
            {!isCollapsed && (
               <span className="truncate text-[15px] font-semibold">On this page</span>
            )}
            <IconButton
               Icon={isCollapsed ? PanelOpenIcon : PanelCloseIcon}
               className="size-8 items-center justify-center p-0 hover:bg-github-canvas-default"
               iconClassName="h-4 w-4"
               noBorder
               title={isCollapsed ? "Show table of contents" : "Hide table of contents"}
               aria-label={isCollapsed ? "Show table of contents" : "Hide table of contents"}
               onClick={() => setIsCollapsed(!isCollapsed)}
            />
         </div>
         {!isCollapsed && (
            <nav aria-label="Markdown outline" className="min-h-0 flex-1 overflow-y-auto px-2 py-2">
               <ul className="m-0 !list-none p-0" style={{ listStyle: "none" }}>
                  {headings.map((heading) => {
                     const active = heading.id === activeId;
                     return (
                        <li key={heading.id}>
                           <button
                              type="button"
                              title={heading.text}
                              aria-current={active ? "location" : undefined}
                              onClick={() => scrollToHeading(heading.id)}
                              style={{ paddingLeft: `${8 + headingIndent(heading.level)}px` }}
                              className={cn(
                                 "relative block w-full truncate rounded-md py-1 pr-2 text-left text-[13px] leading-5 transition-colors",
                                 active
                                    ? "bg-github-canvas-subtle font-medium text-github-fg-default"
                                    : "text-github-fg-muted hover:bg-github-canvas-subtle hover:text-github-fg-default",
                              )}
                           >
                              {active && (
                                 <span className="absolute top-1/2 left-0 h-4 w-[2px] -translate-y-1/2 rounded-full bg-github-accent-fg" />
                              )}
                              {heading.text}
                           </button>
                        </li>
                     );
                  })}
               </ul>
            </nav>
         )}
      </aside>
   );
};
