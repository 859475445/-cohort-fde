# Cohort FDE 09 RC2. Base R >= 4.1 and the recommended survival package.
# Source in RStudio or run Rscript Skill09-Models.R for a synthetic example.
# Real data stay inside the institution. Never submit row-level data to the assistant.
suppressPackageStartupMessages(library(survival))
simulated <- function(){
  seed <- 17122026
  u <- function(){seed <<- (1664525*seed+1013904223) %% 4294967296
    (seed+.5)/4294967296}
  a <- replicate(1200,{
    x <- 10+30*u()
    z <- 3*u()-1.5
    g <- as.integer(u()<.5)
    v <- (x-20)/5
    t <- -log(u())/(.075*exp(-.24*v+.074*v*v+.35*z+.1*g+.09*g*v))
    c(x=x,z=z,g=g,time=min(t,3),event=as.integer(t<=3))
  })
  as.data.frame(t(a))
}
# A single continuous adjustment variable z, binary subgroup g, independent rows.
# No weights, missing values, competing events or left truncation.
run_models <- function(d, target, out, ref, increment, knots, horizon, sap,
                       synthetic=FALSE, approved=FALSE) {
  old_options <- options(warn=2)
  on.exit(options(old_options),add=TRUE)
  stopifnot(is.data.frame(d), all(c("x","z","g","time","event") %in% names(d)),
            length(sap)==1, nzchar(sap), synthetic || isTRUE(approved),
            length(target)==1, target %in% c("logit","cox"),
            length(knots)==4, all(is.finite(knots)), all(diff(knots)>0),
            is.finite(ref), is.finite(increment), increment>0,
            is.finite(horizon), horizon>0)
  d <- d[,c("x","z","g","time","event")]
  stopifnot(all(vapply(d,is.numeric,logical(1))), all(is.finite(as.matrix(d))),
            all(d$g %in% 0:1),all(d$event %in% 0:1),all(d$time>0 & d$time<=horizon),
            min(d$x)<=min(knots),max(d$x)>=max(knots),
            ref>=min(d$x),ref+increment<=max(d$x),min(table(factor(d$g,levels=0:1),factor(d$event,levels=0:1)))>=5)
  if(target=="logit" && any(d$event==0 & d$time<horizon))
    stop("Early censoring is not a non-event in a fixed-horizon logistic model.")
  if(dir.exists(out))stop("Use a new output directory to retain the old analysis.")
  rc <- function(x,k){
    H <- function(a)pmax(x-a,0)^3
    (H(k)-(knots[4]-k)/(knots[4]-knots[3])*H(knots[3])+
       (knots[3]-k)/(knots[4]-knots[3])*H(knots[4]))/(knots[4]-knots[1])^2/increment
  }
  transform_x <- function(tab,x){
    tab$v <- (x-ref)/increment
    tab$h1 <- rc(x,knots[1])
    tab$h2 <- rc(x,knots[2])
    tab
  }
  d <- transform_x(d,d$x)
  fit <- function(rhs,tab=d){
    y <- if(target=="logit") "event" else "Surv(time,event)"
    f <- as.formula(paste(y,"~",paste(rhs,collapse="+")))
    if(length(unique(tab$event))<2)stop("Outcome variation missing")
    if(target=="logit"){
      m <- glm(f,binomial(),data=tab,na.action=na.fail)
      if(!isTRUE(m$converged))stop("No convergence")
    }else m <- coxph(f,data=tab,ties="breslow",x=TRUE,model=TRUE,na.action=na.fail)
    if(any(!is.finite(coef(m)))||any(!is.finite(vcov(m))))stop("Non-estimable model")
    m
  }
  basic <- fit(c("v","z","g"))
  sub0 <- fit(c("v","z"),d[d$g==0,])
  sub1 <- fit(c("v","z"),d[d$g==1,])
  raw <- fit("v")
  trimmed <- fit(c("v","z","g"),d[d$x>=knots[1]&d$x<=knots[4],])
  inter <- fit(c("v","z","g","v:g"))
  spline_fit <- fit(c("v","h1","h2","z","g"))
  models <- list(adjusted=basic,g0=sub0,g1=sub1,crude=raw,trimmed=trimmed,interaction=inter,spline=spline_fit)
  lrt <- function(m,df){
    stopifnot(nobs(m)==nobs(basic))
    pchisq(max(0,2*(as.numeric(logLik(m))-as.numeric(logLik(basic)))),df,lower.tail=FALSE)
  }
  tests <- data.frame(test=c("interaction","nonlinearity"),df=c(1,2),p=c(lrt(inter,1),lrt(spline_fit,2)))
  ci <- function(theta,gradient,m,logscale=TRUE){
    se <- sqrt(max(0,drop(t(gradient)%*%vcov(m)%*%gradient)))
    v <- as.numeric(theta)+c(0,-1,1)*qnorm(.975)*se
    setNames(if(logscale) exp(v) else v,c("estimate","lo","hi"))
  }
  ratio <- if(target=="logit") "OR" else "HR"
  forest <- do.call(rbind,lapply(names(models)[1:5],function(k){
    m <- models[[k]]
    v <- as.numeric(names(coef(m))=="v")
    a <- ci(coef(m)["v"],v,m)
    data.frame(model=k,n=nobs(m),events=if(target=="logit") sum(m$y) else m$nevent,
               estimate=a[1],lo=a[2],hi=a[3],row.names=NULL)
  }))
  X <- function(x){
    new <- transform_x(d,rep(x,nrow(d)))
    M <- model.matrix(~v+h1+h2+z+g,data=new)
    M[,names(coef(spline_fit)),drop=FALSE]
  }
  baseX <- X(ref)
  points <- sort(unique(c(seq(min(d$x),max(d$x),length.out=121),ref,ref+increment)))
  curve <- t(vapply(points,function(x){
    delta <- X(x)[1,]-baseX[1,]
    ci(sum(delta*coef(spline_fit)),delta,spline_fit)
  },c(estimate=0,lo=0,hi=0)))
  curve <- data.frame(x=points,curve)
  if(target=="logit"){
    avg <- function(M){
      p <- plogis(drop(M%*%coef(spline_fit)))
      list(p=mean(p),grad=colMeans(M*(p*(1-p))))
    }
    a <- avg(baseX)
    b <- avg(X(ref+increment))
    std <- rbind(RD=ci(b$p-a$p,b$grad-a$grad,spline_fit,FALSE),
                 RR=ci(log(b$p/a$p),b$grad/b$p-a$grad/a$p,spline_fit))
  }else ph <- lapply(models,function(m)cox.zph(m,transform="km")$table)
  if(!dir.create(out,recursive=TRUE))stop("Output creation failed")
  write.csv(forest,file.path(out,"forest.csv"),row.names=FALSE)
  write.csv(curve,file.path(out,"curve.csv"),row.names=FALSE)
  write.csv(tests,file.path(out,"tests.csv"),row.names=FALSE)
  if(target=="logit"){
    write.csv(std,file.path(out,"standardized.csv"))
    write.csv(data.frame(x=c(ref,ref+increment),risk=c(a$p,b$p)),file.path(out,"risks.csv"),row.names=FALSE)
  }else capture.output(ph,file=file.path(out,"PH-check.txt"))
  co <- do.call(rbind,lapply(names(models),function(k){
    m <- models[[k]]
    data.frame(model=k,term=names(coef(m)),beta=unname(coef(m)),se=unname(sqrt(diag(vcov(m)))))
  }))
  write.csv(co,file.path(out,"coefficients.csv"),row.names=FALSE)
  capture.output(list(sap=sap,synthetic=synthetic,model=target,ref=ref,increment=increment,
                      horizon=horizon,knots=knots,run=Sys.time()),sessionInfo(),file=file.path(out,"audit.txt"))
  pdf(file.path(out,"plots.pdf"),width=8,height=5)
  on.exit(dev.off(),add=TRUE)
  title <- if(synthetic) "SIMULATION" else "Internal review"
  plot(points,curve$estimate,type="n",ylim=range(curve$lo,curve$hi),xlab="Exposure",ylab=ratio,main=paste(title,"/ spline, reference",ref))
  polygon(c(points,rev(points)),c(curve$lo,rev(curve$hi)),border=NA,col="#D1EAE7")
  abline(h=1,lty=2)
  lines(points,curve$estimate,lwd=2,col="#00685F")
  par(mar=c(5,8,4,2))
  plot(forest$estimate,5:1,log="x",xlim=range(forest$lo,forest$hi,1),yaxt="n",xlab=ratio,ylab="",main=paste(title,"/ linear model"))
  axis(2,at=5:1,labels=forest$model,las=1)
  abline(v=1,lty=2)
  segments(forest$lo,5:1,forest$hi,5:1,lwd=2,col="#00685F")
  points(forest$estimate,5:1,pch=16)
  invisible(forest)
}
# Default execution is synthetic only. Do not replace the demo with project records.
root <- tempfile(pattern="Demo09-",tmpdir=getwd())
for(method in c("logit","cox")){
 run_models(simulated(),method,file.path(root,method),20,5,c(11.5,20.5,29.5,38.5),3,"DEMO-09",synthetic=TRUE)
}
message("Simulation written to ",root)
# Regression tests against the JS results independently checked in Python.
check <- function(observed, expected){
  if(any(!is.finite(observed))||length(observed)!=length(expected)||
     max(abs(observed-expected))>0.00002)stop("Reference comparison failed")
}
check(read.csv(file.path(root,"logit","forest.csv"))$estimate,
      c(0.9336721535611913,0.8545252149838348,1.0209716861448102,0.9322131268829803,0.9274638334931118))
check(read.csv(file.path(root,"cox","forest.csv"))$estimate,
      c(0.9380585767383,0.8672401422325037,1.0134940154039622,0.9371555711567225,0.9350064578328414))
check(read.csv(file.path(root,"logit","tests.csv"))$p,c(.03050216,.03296039))
check(read.csv(file.path(root,"cox","tests.csv"))$p,c(.03059887,.02789477))
check(read.csv(file.path(root,"logit","standardized.csv"))$estimate,c(-.02397117,.88765531))
message("PASS: simulation reference checks")
