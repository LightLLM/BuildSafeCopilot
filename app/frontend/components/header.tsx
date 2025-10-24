export function Header() {
  return (
    <header className="border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">BuildSafe Copilot</h1>
            <p className="text-sm text-muted-foreground">
              AI-powered construction compliance with Elastic hybrid search and Vertex AI grounding
            </p>
          </div>
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <span className="px-2 py-1 bg-primary/10 text-primary rounded-md">
              Elastic + Vertex AI
            </span>
          </div>
        </div>
      </div>
    </header>
  )
}









