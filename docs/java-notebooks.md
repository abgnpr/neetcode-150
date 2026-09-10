# Java notebooks

Java notebooks in this repository use IJava 1.3.0, which executes snippets
through JShell. The installed IJava kernel makes these packages available
automatically:

```java
java.lang.*
java.util.*
java.io.*
java.math.*
java.net.*
```

That is why types such as `List`, `ArrayList`, `HashMap`, `File`, `BigInteger`,
and `URI` work without an explicit `import`.

## Imports still needed

JShell does not import the entire Java standard library. Add imports for types
from packages outside the default set, for example:

```java
import java.sql.Connection;
import java.sql.DriverManager;

import java.time.LocalDate;

import java.security.MessageDigest;

import javax.crypto.Cipher;

import java.awt.Color;
import javax.swing.JButton;

import java.util.stream.IntStream;
import java.util.stream.Stream;
import java.util.function.Function;

import java.nio.file.Path;
```

Third-party libraries also need to be added to IJava's classpath before they
can be imported.
