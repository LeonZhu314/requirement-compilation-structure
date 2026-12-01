import { useId, type ReactNode } from "react";

/** Page frame: optional header and footer around the main content. Restyle or replace freely. */
export function Layout({ header, footer, children, className }:
    { header?: ReactNode; footer?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <div className={className ?? "flex min-h-screen flex-col"}>
      {header ? <header>{header}</header> : null}
      <main className="flex-1">{children}</main>
      {footer ? <footer>{footer}</footer> : null}
    </div>
  );
}

/** A titled part of a page: a <section> named by its heading, so it is both the region and the heading of
 *  that title (tests look for either: "Order summary remains visible", "Recent items"). A bare <section>
 *  or a styled <p> title is neither. `level` picks h2 (default) to h4. Do not use it around a field or control
 *  of the same name (a "Comment" box around the "Comment" field): give that part a plain heading instead, since a
 *  section named like the field also matches the field's label in tests. `name` names the region when the
 *  requirements state it apart from the title ("Train Information"(role=region) titled "Train Information:"). */
export function Section({ title, name, level = 2, children, className, titleClassName }:
    { title: string; name?: string; level?: 2 | 3 | 4; children?: ReactNode; className?: string;
      titleClassName?: string }) {
  const id = useId();
  const Heading = `h${level}` as "h2" | "h3" | "h4";
  const heading = <Heading id={id} className={titleClassName ?? "mb-2 font-semibold"}>{title}</Heading>;
  if (name) return <section aria-label={name} className={className}>{heading}{children}</section>;
  return (
    <section aria-labelledby={id} className={className}>
      {heading}
      {children}
    </section>
  );
}

/** A menu of the site (main menu bar, account links, side menu): a <nav> named by `label`. Its entries are
 *  links; tests find them inside the navigation ("Return Home" clicks the Home link of a navigation). */
export function NavMenu({ label, children, className }: { label: string; children: ReactNode; className?: string }) {
  return <nav aria-label={label} className={className ?? "flex items-center gap-4"}>{children}</nav>;
}

/** A value the requirement names without a role (Unit price, Subtotal, Total): a region named by it whose text is
 *  the value, optionally preceded by its visible label. Keep exactly one number in it. A value the requirement gives
 *  "(role=status)" is an <output aria-label> holding only the value instead. */
export function NamedValue({ label, value, showLabel = false, className }:
    { label: string; value: ReactNode; showLabel?: boolean; className?: string }) {
  return (
    <span role="region" aria-label={label} className={className}>
      {showLabel ? <span className="mr-1">{label}</span> : null}{value}
    </span>
  );
}
