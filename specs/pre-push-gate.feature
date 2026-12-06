Feature: Pre-push gate
  Nothing leaves the machine with a local path, a personal email, a private
  term or a non-noreply author.

  Scenario: A pushed file contains a user home path
    Given a file in the push contains a Windows, macOS, WSL or Linux user home path
    When I push
    Then the push is blocked
    And the output names the file and line but not the matched text

  Scenario: A private term is listed outside the repository
    Given the terms file outside the repository lists my machine name
    And a pushed file contains my machine name
    When I push
    Then the push is blocked

  Scenario: A deliberate match is marked
    Given a line that matches carries the marker "leak-scan: allow"
    When I push
    Then that line does not block the push

  Scenario: A commit message leaks
    Given an outgoing commit message contains a user home path
    When I push
    Then the push is blocked and names the commit

  Scenario: Author is not a noreply address
    Given an outgoing commit's author or committer email is not a GitHub noreply address
    When I push
    Then the push is blocked and names the commit

  Scenario: GitHub web merges
    Given an outgoing commit was committed by GitHub's web flow
    When I push
    Then the committer check passes for that commit
