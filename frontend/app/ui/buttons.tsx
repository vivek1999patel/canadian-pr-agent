import Link from 'next/link';

export function FindPRProgram() {
    return (
        <Link
            href="/chat"
            className="mt-2 inline-flex items-center px-4 py-2 rounded bg-blue-600 text-white disabled:opacity-60"
        >
            <span className="hidden md:block">Find PR Programs</span>
        </Link>
    )
}