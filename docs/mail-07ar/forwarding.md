# External forwarding: DEFERRED_BY_SCOPE

Only local aliases to stable mailbox UUIDs are available. No external redirect is
implemented or qualified in this release. C06 is deferred and is not an acceptance
blocker for MAIL-07A-R.

A later implementation must consider envelope rewriting (SRS) for forwarded SPF,
preservation of original DKIM signatures, DMARC alignment failures and recipient
policies. ARC can preserve an authenticated handling chain but does not guarantee
acceptance or replace the receiver's trust decision. It requires explicit signing,
verification and trust configuration. Forwarding must also bound hops, detect
local and cross-domain cycles, avoid backscatter and define bounce ownership.
