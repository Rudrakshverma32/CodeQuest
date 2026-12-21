source("audit.R")
cases <- list("80,NA,5,101,,99"=c(3,1,2,184,2),"NA,NA"=c(0,2,0,0,0),
  ","=c(0,0,2,0,0),"0,100,"=c(2,0,1,100,1),"007,-1,0000,79"=c(2,0,2,86,0),
  "na,NaN"=c(0,0,2,0,0),"100"=c(1,0,0,100,1),"80,80"=c(2,0,0,160,2))
for (input in names(cases)) stopifnot(all(report(audit(input))==cases[[input]]))
cat("PASS 8 exact reports\n")
tokens <- c("","NA","000","79","080","100","101","-1")
expected <- rbind(c(0,0,1,0,0),c(0,1,0,0,0),c(1,0,0,0,0),c(1,0,0,79,0),
                  c(1,0,0,80,1),c(1,0,0,100,1),c(0,0,1,0,0),c(0,0,1,0,0))
for(i in 0:4095) {
  ix <- (i %/% (8^(0:3))) %% 8 + 1
  rows <- audit(paste(tokens[ix],collapse=","))
  stopifnot(identical(rows$field,tokens[ix]),all(report(rows)==colSums(expected[ix,])))
}
cat("PASS 4096 four-field batches\n")
