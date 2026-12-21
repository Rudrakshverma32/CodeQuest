# Java 21 independent and professional practice

This guide complements the verified core path; it is not a claim that external build tools, packages or services have been tested here. Use a trusted JDK 21 installation. CodeQuest compiles with javac where present and otherwise uses the installed OpenJDK compiler module under the same isolation controls. Workshop Java projects use root Main.java and bounded text sources, compiled with annotation processing disabled; they do not install dependencies, launch processes or access a network.

## 1. Packages, classpath and modules
Create src/academy/model/Product.java with package academy.model; move an immutable model into it. Create src/academy/app/Main.java with package academy.app; import academy.model.Product. Compile trusted files outside Workshop with a complete JDK:
```sh
javac -d out src/academy/model/Product.java src/academy/app/Main.java
java -cp out academy.app.Main
```
Use package names that mirror folders. Explore public, protected, package-private and private access using two packages. Explain classpath versus a module-path. For a named-module experiment, declare module academy.app { exports academy.model; } in module-info.java placed at the appropriate source root, compile only that module and run with java --module-path out -m academy.app/academy.app.Main. Verify the layout and module exports in your installed JDK. Workshop specifically expects an unnamed-module root Main.java; export first for these experiments.

## 2. Reproducible build and independent tests
For an exported trusted Java project, create a Maven or Gradle project in a new folder, using its conventional src/main/java and src/test/java structure. Configure the Java toolchain to 21. Declare only reviewed dependencies and pin versions; install tools from trusted sources. Do not run unknown build scripts or weaken sandbox restrictions. Rebuild the application with JUnit tests for invalid inputs, equality/hashCode, exceptions, monetary rounding and deterministic ordering. Learn assertions, parameterized tests and small fakes via an injected interface. Run tests using the tool's test task and record results; use test reports and continuous integration for the trusted repository. Maven, Gradle and JUnit are optional and are not distributed or runtime-verified in this release.

## 3. Debugging, profiling and JVM
Compile with debug information and set a breakpoint before Inventory.sell mutates stock. Step through a failed sale, inspect local variables and object references, and assert that the snapshot and revenue remain unchanged. Explore stack traces, exception causes, suppressed cleanup exceptions and logging with java.util.logging. For a controlled offline benchmark, compare ArrayList indexed access against linked list traversal and different input sizes; perform warmup and multiple runs. Do not infer memory use or asymptotic complexity from a single timing. Study JVM bytecode with javap in a full installed JDK, class loading, garbage collectors, heap sizing, profiling and JIT; these are specialist topics not all available in the bounded sandbox.

## 4. Advanced concurrency
The in-app Java labs run bounded same-process threads; network and subprocess operations are denied. In a trusted external project, add a bounded task queue and cancellation. Practice interrupted waits: preserve interruption when appropriate, avoid swallowing InterruptedException, and clean up in finally. Compare synchronized, atomic single-value updates and locks; define a lock-order invariant for any multi-lock algorithm. Use independent deterministic invariant tests, not sleep-based expectations. Explore virtual threads only with appropriate JDK/tooling and understand they are not faster for every CPU workload. Include explicit executor shutdown, timeouts and error handling. Do not treat the tiny sandbox tests as production concurrency validation.

## 5. Project progression
- Implement an injected DiscountPolicy interface, with exact BigDecimal or integer-cent calculations. Test negative values, boundary rounding and overflow.
- Add a durable local data format with full validation, temporary-file replacement and recovery tests; never deserialize untrusted native Java objects.
- Add a separate JDBC practice project with a reviewed database driver. Use prepared statements, explicit transaction boundaries, rollback, and integration tests. Database dependency is not bundled.
- Explore HTTP clients/server, Spring Boot or other reviewed frameworks externally, with validation, auth, logging, rate limiting and secure configuration. They are separate from this core path and must not be exposed publicly as demo defaults.
- Learn build packaging, dependency management, modules, deployment, observability and architecture through independently reviewed projects.

Finish the six mastery checkpoints and a novel project, explain design choices and obtain code review. Output judging cannot establish your expertise or enforce every technique.
