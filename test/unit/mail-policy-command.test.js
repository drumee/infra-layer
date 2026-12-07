"use strict";
const test = require("node:test"), assert = require("node:assert/strict");
const { authenticationCommand } = require("../../capabilities/mail-service/policy");
test("auth policy query parsing retains command boundaries without a transport origin", () => {
  for (const [target, expected] of [
    ["/auth?command=allow", "allow"], ["/auth?command=report", "report"],
    ["/auth?remote=x&command=%61llow", "allow"], ["/auth", null],
    ["/auth?command=", ""], ["/auth?command=deny", "deny"],
    ["/auth?command=allow&command=report", "allow"],
    ["/auth?command=allow?extra", "allow?extra"],
    ["/auth#fragment?command=allow", null],
    ["/auth?command=allow#fragment", "allow"],
    ["/auth?command=allow%23fragment", "allow#fragment"],
    ["http://policy/auth?command=allow", "allow"],
  ]) assert.equal(authenticationCommand(target), expected, target);
});
