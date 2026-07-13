declare const process: {
  cwd(): string;
  env: Record<string, string | undefined>;
};

declare function fetch(input: string): Promise<{
  status: number;
  json(): Promise<any>;
}>;

declare module 'node:http' {
  export type IncomingMessage = {
    method?: string;
    url?: string;
    headers: { host?: string };
  };

  export type ServerResponse = {
    writeHead(statusCode: number, headers?: Record<string, string>): ServerResponse;
    end(body?: string): void;
  };

  export type Server = {
    address(): { port: number } | string | null;
    close(callback: (error?: Error) => void): void;
    listen(port: number, host?: string, callback?: () => void): Server;
    listen(port: number, callback?: () => void): Server;
  };

  export function createServer(
    handler: (request: IncomingMessage, response: ServerResponse) => void | Promise<void>
  ): Server;
}

declare module 'node:assert/strict' {
  const assert: {
    deepEqual(actual: unknown, expected: unknown): void;
    equal(actual: unknown, expected: unknown): void;
    match(actual: string, expected: RegExp): void;
    notEqual(actual: unknown, expected: unknown): void;
  };
  export default assert;
}

declare module 'node:test' {
  export function describe(name: string, fn: () => void): void;
  export function it(name: string, fn: () => void | Promise<void>): void;
}

declare module 'node:fs' {
  export function createReadStream(path: string): { pipe(destination: unknown): void };
  export function readFileSync(path: string | URL, encoding: 'utf8'): string;
}

declare module 'node:fs/promises' {
  export function cp(source: string, destination: string, options?: { recursive?: boolean }): Promise<void>;
  export function mkdir(path: string, options?: { recursive?: boolean }): Promise<void>;
  export function rm(path: string, options?: { force?: boolean; recursive?: boolean }): Promise<void>;
  export function stat(path: string): Promise<{ isFile(): boolean }>;
  export function writeFile(path: string, data: string): Promise<void>;
}

declare module 'node:path' {
  export function extname(path: string): string;
  export function join(...paths: string[]): string;
  export function normalize(path: string): string;
}
